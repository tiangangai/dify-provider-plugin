"""Unit tests for the model-drift fetch authentication."""

import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest.mock import Mock, patch

from helpers import PLUGIN_DIR

sys.path.insert(0, str(PLUGIN_DIR / "scripts"))

import check_model_drift  # noqa: E402


class TestDriftAuth(unittest.TestCase):
    def test_dt01_fetch_models_sends_bearer_token(self):
        response = Mock()
        response.json.return_value = {"data": [{"id": "model-a"}]}
        with patch.object(check_model_drift.requests, "get", return_value=response) as get:
            result = check_model_drift.fetch_models(
                "https://api.example.com/v1", 5, "api-key"
            )
        self.assertEqual(result, {"model-a"})
        self.assertEqual(
            get.call_args.kwargs["headers"]["Authorization"], "Bearer api-key"
        )

    def test_dt02_missing_keys_sets_failure_report(self):
        with tempfile.TemporaryDirectory() as directory:
            report = Path(directory) / "drift.md"
            stderr = io.StringIO()
            with patch.dict(
                os.environ,
                {"TIANGANG_API_KEY": "", "TIANGANG_TOKEN_PLAN_KEY": ""},
            ), patch.object(
                sys, "argv", ["check_model_drift.py", "--report", str(report)]
            ), patch.object(check_model_drift.requests, "get") as get, redirect_stderr(stderr):
                code = check_model_drift.main()
            text = report.read_text(encoding="utf-8")
        self.assertEqual(code, 2)
        self.assertIn("TIANGANG_API_KEY", text)
        self.assertIn("TIANGANG_TOKEN_PLAN_KEY", text)
        self.assertIn("missing API key", stderr.getvalue())
        get.assert_not_called()


if __name__ == "__main__":
    unittest.main()
