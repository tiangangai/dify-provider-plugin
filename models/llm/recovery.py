"""Retry and fallback policy for Tiangang LLM calls.

These helpers are intentionally independent of the SDK's OpenAI-compatible
request layer.  The model class calls the SDK for the actual request, and uses
this module to decide whether a failed request should be retried, moved to a
fallback model, or surfaced to Dify unchanged.

Only failures that happen before any response output has been yielded are
eligible for recovery.  In particular, a stream that fails after its first
chunk is never replayed: that would duplicate content already shown to the
user.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from enum import Enum

import requests
from dify_plugin.errors.model import InvokeError

FALLBACK_PARAMETER = "fallback_model"
MAX_RETRIES_PARAMETER = "max_retries"
DEFAULT_MAX_RETRIES = 2
MAX_RETRIES_LIMIT = 3
BACKOFF_SECONDS = (0.5, 1.0, 2.0)
WAIT_BUDGET_SECONDS = 20.0

# Statuses where the same request may succeed if it is sent again.
RETRYABLE_STATUS_CODES = frozenset({429, 500, 502, 503, 504})
# The model (or current subscription) is unavailable, but another model may work.
FALLBACK_ONLY_STATUS_CODES = frozenset({404})
TOKEN_PLAN_ENTITLEMENT_MESSAGE = "not included in your token plan subscription"

_HTTP_STATUS_PATTERN = re.compile(r"status code\s+(\d{3})", re.IGNORECASE)


class FailureDisposition(Enum):
    """What the caller should do after a failed request attempt."""

    RETRY = "retry"
    FALLBACK = "fallback"
    FATAL = "fatal"


@dataclass(frozen=True)
class RoutingOptions:
    """Plugin-only model parameters understood by this provider."""

    fallback_model: str | None
    max_retries: int


def clamp_retries(value: object) -> int:
    """Clamp a Dify parameter value to the supported 0..3 range."""

    try:
        retries = int(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return DEFAULT_MAX_RETRIES
    return max(0, min(MAX_RETRIES_LIMIT, retries))


def pop_routing_options(model_parameters: Mapping | None) -> tuple[dict, RoutingOptions]:
    """Remove plugin-only parameters before a request is sent to the API.

    ``fallback_model`` and ``max_retries`` are shown in Dify's model parameter
    form, but they are handled by the plugin and must never reach the upstream
    OpenAI-compatible request body.
    """

    parameters = dict(model_parameters or {})
    fallback = parameters.pop(FALLBACK_PARAMETER, None)
    if isinstance(fallback, str):
        fallback = fallback.strip() or None
    else:
        fallback = None
    raw_retries = parameters.pop(MAX_RETRIES_PARAMETER, DEFAULT_MAX_RETRIES)
    return parameters, RoutingOptions(fallback_model=fallback, max_retries=clamp_retries(raw_retries))


def retry_delay(attempt: int) -> float:
    """Backoff before retry number ``attempt`` (0-based), capped at 2 seconds."""

    index = max(0, min(attempt, len(BACKOFF_SECONDS) - 1))
    return BACKOFF_SECONDS[index]


def _response_status(error: BaseException) -> int | None:
    """Extract the HTTP status from the SDK's OpenAI-compatible error text."""

    if not isinstance(error, InvokeError):
        return None
    match = _HTTP_STATUS_PATTERN.search(str(error))
    if not match:
        return None
    return int(match.group(1))


def classify_failure(error: BaseException) -> FailureDisposition:
    """Classify a request failure into retry, fallback or fatal.

    The classification deliberately errs on the side of not retrying:

    * 429 and the common transient 5xx statuses are retried.
    * 404 and a Token Plan "model not in subscription" 401 can use a fallback
      model immediately.
    * 400, an invalid-key 401, 402, 403, 413, 422 and read timeouts are fatal.
    * Only connection failures (including connect timeouts) are retried.
    """

    message = str(error).lower()
    if TOKEN_PLAN_ENTITLEMENT_MESSAGE in message:
        return FailureDisposition.FALLBACK

    # A read timeout may mean the upstream already accepted and started the
    # request.  Do not send it again; the SDK does not chain a connection error
    # here.  ConnectTimeout, in contrast, is a ConnectionError subclass.
    if isinstance(error, requests.exceptions.ReadTimeout):
        return FailureDisposition.FATAL
    if isinstance(error, requests.exceptions.ConnectionError):
        return FailureDisposition.RETRY

    status = _response_status(error)
    if status in RETRYABLE_STATUS_CODES:
        return FailureDisposition.RETRY
    if status in FALLBACK_ONLY_STATUS_CODES:
        return FailureDisposition.FALLBACK
    return FailureDisposition.FATAL
