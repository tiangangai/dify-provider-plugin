from typing import Any

import requests

from dify_plugin.errors.model import CredentialsValidateFailedError
from dify_plugin.interfaces.model.openai_compatible import (
    provider as oai_compat_provider,
)


class TiangangProvider(oai_compat_provider.OAICompatProvider):
    """Provider class for Tiangang AI."""

    def validate_provider_credentials(self, credentials: dict[str, Any]) -> None:
        """Validate provider credentials by making a minimal API call.

        Uses a lightweight chat completion against a stable, long-available model
        (qwen3.8-27b works for both Token API and Token Plan endpoints).
        """
        api_key = credentials.get("api_key", "")
        base_url = credentials.get("endpoint_url", "")

        if not api_key:
            raise CredentialsValidateFailedError("API Key is required.")

        if not base_url:
            raise CredentialsValidateFailedError("Base URL is required.")

        # Normalize: ensure base_url ends with /v1
        base_url = base_url.rstrip("/")
        if not base_url.endswith("/v1"):
            base_url = f"{base_url}/v1"

        # Use a cheap, always-on model for validation — avoid premium flagship
        payload = {
            "model": "qwen3.8-27b",
            "messages": [{"role": "user", "content": "hi"}],
            "max_tokens": 1,
        }

        try:
            resp = requests.post(
                f"{base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json=payload,
                timeout=15,
            )
        except requests.RequestException as e:
            raise CredentialsValidateFailedError(
                f"Network error while validating credentials: {e}"
            )

        if resp.status_code == 200:
            return  # Validation passed

        try:
            detail = resp.json().get("error", {}).get("message", resp.text[:200])
        except Exception:
            detail = resp.text[:200]

        if resp.status_code == 401:
            raise CredentialsValidateFailedError(
                f"Invalid API Key (401 Unauthorized). Please check your key at tiangangaitp.com"
            )
        elif resp.status_code == 404:
            raise CredentialsValidateFailedError(
                f"Base URL not found (404). Please check the endpoint. Got: {base_url}"
            )
        elif resp.status_code == 400 and "model" in str(detail).lower():
            # Fallback: qwen3.8-27b not available on this endpoint
            # Try minimax-m2.5 as a second attempt
            return self._validate_with_fallback(credentials, base_url, api_key)
        else:
            raise CredentialsValidateFailedError(
                f"Credential validation failed (HTTP {resp.status_code}): {detail}"
            )

    def _validate_with_fallback(
        self, credentials: dict[str, Any], base_url: str, api_key: str
    ) -> None:
        """Fallback validation using minimax-m2.5 if qwen3.8-27b isn't available."""
        payload = {
            "model": "minimax-m2.5",
            "messages": [{"role": "user", "content": "hi"}],
            "max_tokens": 1,
        }

        try:
            resp = requests.post(
                f"{base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json=payload,
                timeout=15,
            )
        except requests.RequestException as e:
            raise CredentialsValidateFailedError(
                f"Network error during fallback validation: {e}"
            )

        if resp.status_code != 200:
            raise CredentialsValidateFailedError(
                f"Credential validation failed on all fallback attempts (HTTP {resp.status_code})."
            )
