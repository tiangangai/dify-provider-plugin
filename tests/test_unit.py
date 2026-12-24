"""B. Unit tests for credential handling (no network, HTTP mocked)."""

import json
import unittest
from unittest.mock import Mock, patch

from helpers import EXPECTED_VISION, LLM_DIR, load_model_docs, sdk_available

from dify_plugin.errors.model import CredentialsValidateFailedError  # noqa: E402

from models.llm.llm import TiangangLLM  # noqa: E402
from provider.tiangang import TiangangProvider  # noqa: E402


def _response(status=200, payload=None, text=None):
    response = Mock()
    response.status_code = status
    response.text = text if text is not None else json.dumps(payload or {})
    response.json.return_value = payload if payload is not None else {}
    return response


@unittest.skipUnless(sdk_available(), "dify_plugin SDK not installed")
class TestLLMCredentials(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from dify_plugin.entities.model import AIModelEntity

        cls.schemas = [
            AIModelEntity(**doc) for doc in load_model_docs(LLM_DIR).values()
        ]
        cls.llm = TiangangLLM(cls.schemas)

    def test_ut01_predefined_models_get_mode_and_context_size(self):
        credentials = {"api_key": "k", "endpoint_url": "https://e/v1"}
        for schema in self.schemas:
            with self.subTest(model=schema.model):
                merged = self.llm._augment_credentials(schema.model, credentials)
                self.assertEqual(merged["mode"], "chat")
                self.assertGreater(int(merged["context_size"]), 0)
                self.assertEqual(merged["api_key"], "k")
                self.assertEqual(merged["endpoint_url"], "https://e/v1")
                self.assertEqual(merged["function_calling_type"], "tool_call")
                self.assertEqual(
                    merged["vision_support"],
                    "support" if schema.model in EXPECTED_VISION else "not_support",
                )

    def test_ut02_credentials_not_mutated(self):
        credentials = {"api_key": "k", "endpoint_url": "https://e/v1"}
        self.llm._augment_credentials("kimi-k3", credentials)
        self.assertEqual(credentials, {"api_key": "k", "endpoint_url": "https://e/v1"})

    def test_ut03_custom_model_credentials_passthrough(self):
        credentials = {"mode": "completion", "api_key": "k", "endpoint_url": "https://e"}
        merged = self.llm._augment_credentials("some-new-model", credentials)
        self.assertEqual(merged, credentials)

    def test_ut04_unknown_model_does_not_raise(self):
        credentials = {"api_key": "k"}
        self.assertEqual(self.llm._augment_credentials("no-such-model", credentials), credentials)


class TestProviderValidation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # The daemon injects provider_schemas/model_factory; validation logic
        # under test does not touch instance state, so bypass __init__.
        cls.provider = TiangangProvider.__new__(TiangangProvider)

    @patch("provider.tiangang.requests.post")
    def test_ut05_missing_api_key(self, post):
        with self.assertRaises(CredentialsValidateFailedError) as ctx:
            self.provider.validate_provider_credentials({"endpoint_url": "https://e/v1"})
        self.assertIn("API Key", str(ctx.exception))
        post.assert_not_called()

    @patch("provider.tiangang.requests.post")
    def test_ut06_missing_endpoint(self, post):
        with self.assertRaises(CredentialsValidateFailedError) as ctx:
            self.provider.validate_provider_credentials({"api_key": "k"})
        self.assertIn("Base URL", str(ctx.exception))
        post.assert_not_called()

    @patch("provider.tiangang.requests.post")
    def test_ut07_http_200_passes(self, post):
        post.return_value = _response(200, {"object": "chat.completion"})
        self.assertIsNone(
            self.provider.validate_provider_credentials(
                {"api_key": "k", "endpoint_url": "https://e/v1"}
            )
        )
        self.assertEqual(post.call_count, 1)

    @patch("provider.tiangang.requests.post")
    def test_ut08_http_401(self, post):
        post.return_value = _response(401, {"error": {"message": "invalid token"}})
        with self.assertRaises(CredentialsValidateFailedError) as ctx:
            self.provider.validate_provider_credentials(
                {"api_key": "bad", "endpoint_url": "https://e/v1"}
            )
        self.assertIn("401", str(ctx.exception))

    @patch("provider.tiangang.requests.post")
    def test_ut09_http_404(self, post):
        post.return_value = _response(404, {"error": {"message": "not found"}})
        with self.assertRaises(CredentialsValidateFailedError) as ctx:
            self.provider.validate_provider_credentials(
                {"api_key": "k", "endpoint_url": "https://e/v1"}
            )
        self.assertIn("404", str(ctx.exception))

    @patch("provider.tiangang.requests.post")
    def test_ut10_model_error_triggers_fallback(self, post):
        post.side_effect = [
            _response(400, {"error": {"message": "model not found"}}),
            _response(200, {"object": "chat.completion"}),
        ]
        self.provider.validate_provider_credentials(
            {"api_key": "k", "endpoint_url": "https://e/v1"}
        )
        self.assertEqual(post.call_count, 2)
        self.assertEqual(post.call_args_list[0].kwargs["json"]["model"], "kimi-k3.1-pro")
        self.assertEqual(post.call_args_list[1].kwargs["json"]["model"], "minimax-m2.5")

    @patch("provider.tiangang.requests.post")
    def test_ut11_other_400_does_not_fallback(self, post):
        post.return_value = _response(400, {"error": {"message": "bad request"}})
        with self.assertRaises(CredentialsValidateFailedError):
            self.provider.validate_provider_credentials(
                {"api_key": "k", "endpoint_url": "https://e/v1"}
            )
        self.assertEqual(post.call_count, 1)

    @patch("provider.tiangang.requests.post")
    def test_ut12_network_error_is_wrapped(self, post):
        post.side_effect = __import__("requests").RequestException("boom")
        with self.assertRaises(CredentialsValidateFailedError) as ctx:
            self.provider.validate_provider_credentials(
                {"api_key": "k", "endpoint_url": "https://e/v1"}
            )
        self.assertIn("Network error", str(ctx.exception))

    @patch("provider.tiangang.requests.post")
    def test_ut13_url_normalization(self, post):
        post.return_value = _response(200)
        cases = {
            "https://api.example.com": "https://api.example.com/v1/chat/completions",
            "https://api.example.com/": "https://api.example.com/v1/chat/completions",
            "https://api.example.com/v1": "https://api.example.com/v1/chat/completions",
            "https://api.example.com/v1/": "https://api.example.com/v1/chat/completions",
        }
        for endpoint, expected in cases.items():
            with self.subTest(endpoint=endpoint):
                self.provider.validate_provider_credentials(
                    {"api_key": "k", "endpoint_url": endpoint}
                )
                self.assertEqual(post.call_args.args[0], expected)

    @patch("provider.tiangang.requests.post")
    def test_ut14_validation_payload_is_cheap(self, post):
        post.return_value = _response(200)
        self.provider.validate_provider_credentials(
            {"api_key": "k", "endpoint_url": "https://e/v1"}
        )
        payload = post.call_args.kwargs["json"]
        self.assertEqual(payload["model"], "kimi-k3.1-pro")
        self.assertEqual(payload["max_tokens"], 1)


if __name__ == "__main__":
    unittest.main()
