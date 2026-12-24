"""C/D. Live checks against the Tiangang API.

C (contract) needs both product API keys because /v1/models requires
authentication. D (inference) is skipped unless TIANGANG_API_KEY is set, and
defaults to a single model with max_tokens=8 to keep cost negligible. Set
TIANGANG_LIVE_MODELS=all for the 14-model smoke run.
"""

import base64
import json
import os
import struct
import unittest
import zlib

import yaml

from helpers import EXPECTED_LLM, EXPECTED_TOKEN_PLAN, LLM_DIR, PLUGIN_DIR, load_model_docs

import requests  # noqa: E402  (must be imported after the Dify SDK helper)

from dify_plugin.entities.model import AIModelEntity  # noqa: E402
from dify_plugin.entities.model.message import UserPromptMessage  # noqa: E402
from dify_plugin.errors.model import InvokeError  # noqa: E402

from models.llm.llm import TiangangLLM  # noqa: E402

NETWORK = os.environ.get("TIANGANG_SKIP_NETWORK") != "1"
API_BASE = os.environ.get("TIANGANG_BASE_URL", "https://api.tiangangaitp.com/v1").rstrip("/")
PLAN_BASE = "https://token-plan.tiangangaitp.com/v1"
API_KEY = os.environ.get("TIANGANG_API_KEY")
PLAN_KEY = os.environ.get("TIANGANG_TOKEN_PLAN_KEY")
DEFAULT_MODEL = os.environ.get("TIANGANG_LIVE_MODEL", "deepseek-v4-flash")
LIVE_MODELS = os.environ.get("TIANGANG_LIVE_MODELS", DEFAULT_MODEL)


def _red_png(width=8, height=8):
    """Build a minimal valid solid-red PNG without third-party libraries."""
    raw = b"".join(b"\x00" + bytes((255, 0, 0)) * width for _ in range(height))

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )


def fetch_models(base, key):
    response = requests.get(
        f"{base}/models",
        headers={"Authorization": f"Bearer {key}"},
        timeout=20,
    )
    response.raise_for_status()
    return {item["id"] for item in response.json().get("data", [])}


def post(path, payload, key=API_KEY, base=API_BASE, stream=False):
    return requests.post(
        f"{base}/{path.lstrip('/')}",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json=payload,
        timeout=120,
        stream=stream,
    )


@unittest.skipUnless(NETWORK, "network checks disabled")
class TestLiveContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not API_KEY or not PLAN_KEY:
            raise unittest.SkipTest(
                "TIANGANG_API_KEY and TIANGANG_TOKEN_PLAN_KEY required for /v1/models contract checks"
            )
        cls.api_models = fetch_models(API_BASE, API_KEY)
        cls.plan_models = fetch_models(PLAN_BASE, PLAN_KEY)

    def test_api01_model_endpoints_reachable(self):
        self.assertGreater(len(self.api_models), 10)
        self.assertGreater(len(self.plan_models), 0)

    def test_api02_predefined_llms_on_token_api(self):
        missing = sorted(EXPECTED_LLM - self.api_models)
        self.assertEqual(missing, [], f"missing on Token API: {missing}")

    def test_api03_predefined_llms_on_token_plan(self):
        self.assertTrue(EXPECTED_TOKEN_PLAN <= EXPECTED_LLM)
        missing = sorted(EXPECTED_TOKEN_PLAN - self.plan_models)
        self.assertEqual(missing, [], f"missing on Token Plan: {missing}")

    def test_api04_report_model_drift(self):
        catalog = yaml.safe_load(
            (PLUGIN_DIR / "model-catalog" / "models.yaml").read_text(encoding="utf-8")
        )
        known_ids = {model["id"] for model in catalog["models"]}
        known_ids.update(
            entry["id"] for entry in catalog["ignored"] if "id" in entry
        )
        prefixes = tuple(
            entry["prefix"] for entry in catalog["ignored"] if "prefix" in entry
        )
        new_models = sorted(
            model_id
            for model_id in self.api_models
            if model_id not in known_ids and not model_id.startswith(prefixes)
        )
        print(f"\n[drift] {len(new_models)} live models not declared by the plugin:")
        for name in new_models:
            print(f"  - {name}")


class _InferenceBase(unittest.TestCase):
    def setUp(self):
        if not NETWORK:
            self.skipTest("network checks disabled")
        if not API_KEY:
            self.skipTest("TIANGANG_API_KEY not set")

    def assert_chat_ok(self, model, max_tokens=8, require_content=True):
        response = post(
            "chat/completions",
            {"model": model, "messages": [{"role": "user", "content": "Reply with: ok"}], "max_tokens": max_tokens},
        )
        self.assertEqual(response.status_code, 200, response.text[:400])
        body = response.json()
        self.assertTrue(body.get("choices"), body)
        if require_content:
            self.assertTrue(body["choices"][0]["message"].get("content"), body)
        return body


class TestLiveInference(_InferenceBase):
    def test_lv01_chat_non_stream(self):
        self.assert_chat_ok(DEFAULT_MODEL)

    def test_lv02_chat_stream(self):
        response = post(
            "chat/completions",
            {"model": DEFAULT_MODEL, "messages": [{"role": "user", "content": "Reply with: ok"}],
             "max_tokens": 8, "stream": True},
            stream=True,
        )
        self.assertEqual(response.status_code, 200, response.text[:400])
        chunks = [line for line in response.iter_lines(decode_unicode=True) if line]
        self.assertTrue(any(line.startswith("data:") for line in chunks), chunks[:5])
        self.assertTrue(any("[DONE]" in line for line in chunks))

    def test_lv03_tool_calling(self):
        tools = [{
            "type": "function",
            "function": {
                "name": "get_weather",
                "description": "Get current weather for a city",
                "parameters": {
                    "type": "object",
                    "properties": {"city": {"type": "string"}},
                    "required": ["city"],
                },
            },
        }]
        response = post(
            "chat/completions",
            {
                "model": DEFAULT_MODEL,
                "messages": [{"role": "user", "content": "What is the weather in Beijing? Use the tool."}],
                "tools": tools,
                "tool_choice": "auto",
                "max_tokens": 64,
            },
        )
        self.assertEqual(response.status_code, 200, response.text[:400])
        message = response.json()["choices"][0]["message"]
        self.assertTrue(message.get("tool_calls"), f"no tool_calls: {json.dumps(message, ensure_ascii=False)[:300]}")

    def test_lv04_params_forwarded(self):
        # max_tokens caps the visible answer; usage.completion_tokens also counts
        # reasoning_tokens on Tiangang, so it can legitimately exceed max_tokens.
        body = self.assert_chat_ok(DEFAULT_MODEL, max_tokens=5)
        content = body["choices"][0]["message"]["content"]
        self.assertLessEqual(len(content), 16)

    def test_lv05_invalid_model(self):
        response = post(
            "chat/completions",
            {"model": "no-such-model-xyz", "messages": [{"role": "user", "content": "hi"}], "max_tokens": 1},
        )
        self.assertIn(response.status_code, (400, 404))
        self.assertTrue(response.text)

    def test_lv06_invalid_key(self):
        response = post(
            "chat/completions",
            {"model": DEFAULT_MODEL, "messages": [{"role": "user", "content": "hi"}], "max_tokens": 1},
            key="sk-invalid-key",
        )
        self.assertEqual(response.status_code, 401, response.text[:300])

    @unittest.skipUnless(PLAN_KEY, "TIANGANG_TOKEN_PLAN_KEY not set")
    def test_lv07_token_plan_chat(self):
        for model in sorted(EXPECTED_TOKEN_PLAN):
            with self.subTest(model=model):
                response = post(
                    "chat/completions",
                    {"model": model, "messages": [{"role": "user", "content": "Reply with: ok"}], "max_tokens": 8},
                    key=PLAN_KEY,
                    base=PLAN_BASE,
                )
                self.assertEqual(response.status_code, 200, response.text[:400])

    @unittest.skipUnless(os.environ.get("TIANGANG_VISION_TEST") == "1", "vision test disabled")
    def test_lv08_vision(self):
        png = base64.b64encode(_red_png()).decode()
        model = os.environ.get("TIANGANG_VISION_MODEL", "kimi-k3")
        response = post(
            "chat/completions",
            {
                "model": model,
                "messages": [{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "What color is this image? One word."},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{png}"}},
                    ],
                }],
                "max_tokens": 16,
            },
        )
        self.assertEqual(response.status_code, 200, response.text[:400])

    def test_lv09_catalog_model_smoke(self):
        if os.environ.get("TIANGANG_LIVE_MODELS") != "all":
            self.skipTest("set TIANGANG_LIVE_MODELS=all to run the 14-model smoke test")
        failures = []
        for model in sorted(EXPECTED_LLM):
            with self.subTest(model=model):
                try:
                    # Reasoning models may return empty content within a 8-token
                    # budget (finish_reason=length); reachability is what matters.
                    self.assert_chat_ok(model, require_content=False)
                except AssertionError as error:
                    failures.append(f"{model}: {error}")
        self.assertEqual(failures, [], "\n".join(failures))


@unittest.skipUnless(NETWORK, "network checks disabled")
class TestLiveRecovery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.llm = TiangangLLM(
            [AIModelEntity(**doc) for doc in load_model_docs(LLM_DIR).values()]
        )

    def setUp(self):
        if not PLAN_KEY:
            self.skipTest("TIANGANG_TOKEN_PLAN_KEY not set")

    def test_lv10_fallback_on_token_plan_entitlement(self):
        """kimi-k3 is not included in Token Plan; fall back to kimi-k3.1-pro."""
        credentials = {"api_key": PLAN_KEY, "endpoint_url": PLAN_BASE}
        messages = [UserPromptMessage(content="Reply with: ok")]
        parameters = {
            "fallback_model": "kimi-k3.1-pro",
            "max_retries": 0,
            "max_tokens": 8,
        }

        with self.assertRaises(InvokeError):
            self.llm._invoke(
                "kimi-k3",
                credentials,
                messages,
                {"max_retries": 0, "max_tokens": 8},
                stream=False,
            )

        result = self.llm._invoke(
            "kimi-k3", credentials, messages, dict(parameters), stream=False
        )
        self.assertIsNotNone(result)
        self.assertEqual(result.model, "kimi-k3.1-pro")

        chunks = list(
            self.llm._invoke("kimi-k3", credentials, messages, dict(parameters), stream=True)
        )
        self.assertTrue(chunks)
        self.assertEqual(chunks[-1].model, "kimi-k3.1-pro")


if __name__ == "__main__":
    unittest.main()
