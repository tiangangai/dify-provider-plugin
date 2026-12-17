"""Unit tests for the fallback/retry policy (no network)."""

import unittest
from unittest.mock import Mock, patch

from helpers import LLM_DIR, load_model_docs, sdk_available

from dify_plugin.entities.model import AIModelEntity  # noqa: E402
from dify_plugin.entities.model.message import (  # noqa: E402
    ImagePromptMessageContent,
    PromptMessageTool,
    UserPromptMessage,
)
from dify_plugin.errors.model import InvokeError  # noqa: E402
from dify_plugin.interfaces.model.openai_compatible import llm as base_llm  # noqa: E402

from models.llm.llm import TiangangLLM  # noqa: E402
from models.llm.recovery import (  # noqa: E402
    FailureDisposition,
    clamp_retries,
    classify_failure,
    pop_routing_options,
)

CREDENTIALS = {"api_key": "k", "endpoint_url": "https://e/v1"}


def http_error(status, message="boom"):
    return InvokeError(f"API request failed with status code {status}: {message}")


def fake_base(invoke_impl):
    """Turn a model -> result mapping/function into an OAICompat._invoke patch."""

    def _invoke(
        self,
        model,
        credentials,
        prompt_messages,
        model_parameters,
        tools=None,
        stop=None,
        stream=True,
        user=None,
    ):
        return invoke_impl(
            self,
            model,
            credentials,
            prompt_messages,
            model_parameters,
            tools,
            stop,
            stream,
            user,
        )

    return patch.object(base_llm.OAICompatLargeLanguageModel, "_invoke", new=_invoke)


@unittest.skipUnless(sdk_available(), "dify_plugin SDK not installed")
class TestRecoveryPolicy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schemas = [
            AIModelEntity(**doc) for doc in load_model_docs(LLM_DIR).values()
        ]
        cls.llm = TiangangLLM(cls.schemas)

    def prompt(self):
        return [UserPromptMessage(content="hi")]

    def test_rt01_parameters_are_removed_and_clamped(self):
        parameters, routing = pop_routing_options(
            {
                "fallback_model": "  kimi-k3.1-pro  ",
                "max_retries": "9",
                "temperature": 0.2,
            }
        )
        self.assertEqual(parameters, {"temperature": 0.2})
        self.assertEqual(routing.fallback_model, "kimi-k3.1-pro")
        self.assertEqual(routing.max_retries, 3)

        _, empty = pop_routing_options(None)
        self.assertIsNone(empty.fallback_model)
        self.assertEqual(empty.max_retries, 2)
        self.assertEqual(clamp_retries("not-a-number"), 2)
        self.assertEqual(clamp_retries(-5), 0)

    def test_rt02_error_classification(self):
        for status in (429, 500, 502, 503, 504):
            self.assertIs(classify_failure(http_error(status)), FailureDisposition.RETRY, status)
        for status in (400, 401, 402, 403, 413, 422):
            self.assertIs(classify_failure(http_error(status)), FailureDisposition.FATAL, status)
        self.assertIs(classify_failure(http_error(404)), FailureDisposition.FALLBACK)
        self.assertIs(
            classify_failure(
                http_error(401, "The model 'kimi-k3' is not included in your Token Plan subscription.")
            ),
            FailureDisposition.FALLBACK,
        )
        self.assertIs(
            classify_failure(__import__("requests").exceptions.ConnectionError("boom")),
            FailureDisposition.RETRY,
        )
        self.assertIs(
            classify_failure(__import__("requests").exceptions.ConnectTimeout("boom")),
            FailureDisposition.RETRY,
        )
        self.assertIs(
            classify_failure(__import__("requests").exceptions.ReadTimeout("boom")),
            FailureDisposition.FATAL,
        )

    def test_rt03_retry_same_model_before_success(self):
        calls = []
        sleeps = []

        def invoke(self, model, credentials, prompt_messages, model_parameters, tools=None, stop=None, stream=True, user=None):
            calls.append((model, dict(model_parameters)))
            if len(calls) <= 2:
                raise http_error(429)
            return "result"

        with fake_base(invoke), patch("models.llm.llm.time.sleep", side_effect=sleeps.append):
            result = self.llm._invoke(
                "kimi-k3",
                CREDENTIALS,
                self.prompt(),
                {"temp": 0.3, "max_retries": 2, "fallback_model": "kimi-k3.1-pro"},
                stream=False,
            )
        self.assertEqual(result, "result")
        self.assertEqual([call[0] for call in calls], ["kimi-k3", "kimi-k3", "kimi-k3"])
        self.assertEqual(sleeps, [0.5, 1.0])
        self.assertEqual(calls[0][1], {"temp": 0.3})

    def test_rt04_fallback_after_primary_retries_are_exhausted(self):
        calls = []

        def invoke(self, model, credentials, prompt_messages, model_parameters, tools=None, stop=None, stream=True, user=None):
            calls.append((model, dict(model_parameters), dict(credentials)))
            if model == "kimi-k3":
                raise http_error(503)
            return "fallback-result"

        with fake_base(invoke), patch("models.llm.llm.time.sleep"):
            result = self.llm._invoke(
                "kimi-k3",
                CREDENTIALS,
                self.prompt(),
                {"fallback_model": "kimi-k3.1-pro", "max_retries": 1, "temperature": 0.2},
                stream=False,
            )
        self.assertEqual(result, "fallback-result")
        self.assertEqual([call[0] for call in calls], ["kimi-k3", "kimi-k3", "kimi-k3.1-pro"])
        self.assertEqual(calls[-1][1], {"temperature": 0.2})
        fallback_credentials = calls[-1][2]
        self.assertEqual(fallback_credentials["function_calling_type"], "tool_call")
        self.assertEqual(fallback_credentials["vision_support"], "support")
        self.assertEqual(fallback_credentials["mode"], "chat")

    def test_rt05_fatal_error_does_not_retry_or_fallback(self):
        calls = []

        def invoke(self, model, credentials, prompt_messages, model_parameters, tools=None, stop=None, stream=True, user=None):
            calls.append(model)
            raise http_error(400, "bad request")

        with fake_base(invoke), patch("models.llm.llm.time.sleep") as sleep:
            with self.assertRaises(InvokeError):
                self.llm._invoke(
                    "kimi-k3",
                    CREDENTIALS,
                    self.prompt(),
                    {"fallback_model": "kimi-k3.1-pro", "max_retries": 2},
                    stream=False,
                )
        self.assertEqual(calls, ["kimi-k3"])
        sleep.assert_not_called()

    def test_rt06_fallback_model_can_answer_before_any_stream_chunk(self):
        calls = []

        def invoke(self, model, credentials, prompt_messages, model_parameters, tools=None, stop=None, stream=True, user=None):
            calls.append(model)
            if model == "kimi-k3":
                raise http_error(503)

            def chunks():
                yield "a"
                yield "b"

            return chunks()

        with fake_base(invoke), patch("models.llm.llm.time.sleep"):
            generator = self.llm._invoke(
                "kimi-k3",
                CREDENTIALS,
                self.prompt(),
                {"fallback_model": "kimi-k3.1-pro", "max_retries": 0},
            )
            self.assertEqual(list(generator), ["a", "b"])
        self.assertEqual(calls, ["kimi-k3", "kimi-k3.1-pro"])

    def test_rt07_stream_is_not_replayed_after_first_chunk(self):
        calls = []

        def invoke(self, model, credentials, prompt_messages, model_parameters, tools=None, stop=None, stream=True, user=None):
            calls.append(model)

            def chunks():
                yield "already-shown"
                raise http_error(503)

            return chunks()

        with fake_base(invoke), patch("models.llm.llm.time.sleep"):
            generator = self.llm._invoke(
                "kimi-k3",
                CREDENTIALS,
                self.prompt(),
                {"fallback_model": "kimi-k3.1-pro", "max_retries": 2},
            )
            self.assertEqual(next(generator), "already-shown")
            with self.assertRaises(InvokeError):
                next(generator)
        self.assertEqual(calls, ["kimi-k3"])

    def test_rt08_fallback_requires_vision_for_image_input(self):
        calls = []
        image = ImagePromptMessageContent(format="png", base64_data="aGk=", mime_type="image/png")
        messages = [UserPromptMessage(content=[image])]

        def invoke(self, model, credentials, prompt_messages, model_parameters, tools=None, stop=None, stream=True, user=None):
            calls.append(model)
            raise http_error(503)

        with fake_base(invoke), patch("models.llm.llm.time.sleep"):
            with self.assertRaises(InvokeError):
                self.llm._invoke(
                    "kimi-k3",
                    CREDENTIALS,
                    messages,
                    {"fallback_model": "deepseek-v4-pro", "max_retries": 0},
                    stream=False,
                )
        self.assertEqual(calls, ["kimi-k3"])

    def test_rt09_fallback_requires_enough_context(self):
        calls = []

        def invoke(self, model, credentials, prompt_messages, model_parameters, tools=None, stop=None, stream=True, user=None):
            calls.append(model)
            raise http_error(503)

        with fake_base(invoke), patch("models.llm.llm.time.sleep"), patch.object(
            base_llm.OAICompatLargeLanguageModel,
            "get_num_tokens",
            new=lambda self, model, credentials, prompt_messages, tools=None: 300000,
        ):
            with self.assertRaises(InvokeError):
                self.llm._invoke(
                    "kimi-k3",
                    CREDENTIALS,
                    self.prompt(),
                    {"fallback_model": "kimi-k2.6", "max_retries": 0},
                    stream=False,
                )
        self.assertEqual(calls, ["kimi-k3"])

    def test_rt10_fallback_requires_tool_calling(self):
        schema = Mock()
        schema.features = []
        with patch.object(self.llm, "get_model_schema", return_value=schema):
            route, reason = self.llm._fallback_route(
                "some-model",
                CREDENTIALS,
                self.prompt(),
                {},
                [PromptMessageTool(name="t", description="d", parameters={})],
            )
        self.assertIsNone(route)
        self.assertIn("tool calls", reason)

    def test_rt11_same_fallback_is_ignored(self):
        calls = []

        def invoke(self, model, credentials, prompt_messages, model_parameters, tools=None, stop=None, stream=True, user=None):
            calls.append(model)
            raise http_error(503)

        with fake_base(invoke), patch("models.llm.llm.time.sleep"):
            with self.assertRaises(InvokeError):
                self.llm._invoke(
                    "kimi-k3",
                    CREDENTIALS,
                    self.prompt(),
                    {"fallback_model": "kimi-k3", "max_retries": 0},
                    stream=False,
                )
        self.assertEqual(calls, ["kimi-k3"])

    def test_rt12_compatible_fallback_accepts_tools_and_images(self):
        calls = []
        image = ImagePromptMessageContent(format="png", base64_data="aGk=", mime_type="image/png")
        messages = [UserPromptMessage(content=[image])]
        tools = [PromptMessageTool(name="t", description="d", parameters={"type": "object", "properties": {}})]

        def invoke(self, model, credentials, prompt_messages, model_parameters, tools=None, stop=None, stream=True, user=None):
            calls.append(model)
            if model == "kimi-k3":
                raise http_error(503)
            return "fallback-result"

        with fake_base(invoke), patch("models.llm.llm.time.sleep"):
            result = self.llm._invoke(
                "kimi-k3",
                CREDENTIALS,
                messages,
                {"fallback_model": "kimi-k3.1-pro", "max_retries": 0},
                tools=tools,
                stream=False,
            )
        self.assertEqual(result, "fallback-result")
        self.assertEqual(calls, ["kimi-k3", "kimi-k3.1-pro"])

    def test_rt13_token_plan_entitlement_goes_straight_to_fallback(self):
        calls = []

        def invoke(self, model, credentials, prompt_messages, model_parameters, tools=None, stop=None, stream=True, user=None):
            calls.append(model)
            if model == "kimi-k3":
                raise http_error(
                    401,
                    "The model 'kimi-k3' is not included in your Token Plan subscription.",
                )
            return "fallback-result"

        with fake_base(invoke), patch("models.llm.llm.time.sleep") as sleep:
            result = self.llm._invoke(
                "kimi-k3",
                CREDENTIALS,
                self.prompt(),
                {"fallback_model": "kimi-k3.1-pro", "max_retries": 2},
                stream=False,
            )
        self.assertEqual(result, "fallback-result")
        self.assertEqual(calls, ["kimi-k3", "kimi-k3.1-pro"])
        sleep.assert_not_called()


if __name__ == "__main__":
    unittest.main()
