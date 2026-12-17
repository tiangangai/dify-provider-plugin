import logging
import time
from collections.abc import Generator, Mapping
from enum import Enum

from dify_plugin.entities.model.llm import LLMResult, LLMResultChunk
from dify_plugin.entities.model.message import PromptMessage, PromptMessageTool
from dify_plugin.interfaces.model.openai_compatible import llm as oai_compat_llm

from models.llm.recovery import (
    WAIT_BUDGET_SECONDS,
    FailureDisposition,
    classify_failure,
    pop_routing_options,
    retry_delay,
)

logger = logging.getLogger(__name__)


class TiangangLLM(oai_compat_llm.OAICompatLargeLanguageModel):
    """Large Language Model implementation for Tiangang AI.

    The OAICompat base class reads `mode` (and uses `context_size`) directly
    from credentials. For predefined models those values live in the model
    declaration (`model_properties`), not in credentials, so we merge them in
    before delegating to the base class. Customizable models already carry
    `mode` in their own credentials and are left untouched.

    In addition to the OpenAI-compatible request, this class provides an
    optional model-level fallback and a bounded retry policy. Both are plugin
    behavior: the Dify-only parameters are removed before the request reaches
    Tiangang.
    """

    def _invoke(
        self,
        model: str,
        credentials: dict,
        prompt_messages: list[PromptMessage],
        model_parameters: dict,
        tools: list[PromptMessageTool] | None = None,
        stop: list[str] | None = None,
        stream: bool = True,
        user: str | None = None,
    ) -> LLMResult | Generator[LLMResultChunk, None, None]:
        parameters, routing = pop_routing_options(model_parameters)
        original_credentials = dict(credentials)
        candidates = self._candidate_routes(
            model,
            original_credentials,
            routing.fallback_model,
            prompt_messages,
            parameters,
            tools,
        )

        if stream:
            return self._invoke_stream(
                candidates,
                prompt_messages,
                parameters,
                tools,
                stop,
                user,
                routing.max_retries,
            )
        return self._invoke_blocking(
            candidates,
            prompt_messages,
            parameters,
            tools,
            stop,
            user,
            routing.max_retries,
        )

    def _candidate_routes(
        self,
        model: str,
        credentials: Mapping,
        fallback_model: str | None,
        prompt_messages: list[PromptMessage],
        model_parameters: dict,
        tools: list[PromptMessageTool] | None,
    ) -> Generator[tuple[str, dict], None, None]:
        """Yield the primary route, then an optional compatible fallback.

        The fallback is evaluated lazily: if the primary route succeeds, no
        schema or token-count work for the fallback is performed.
        """

        yield model, self._augment_credentials(model, credentials)

        if not fallback_model or fallback_model == model:
            return

        route, reason = self._fallback_route(
            fallback_model,
            credentials,
            prompt_messages,
            model_parameters,
            tools,
        )
        if route is None:
            logger.warning("Tiangang fallback model %r was not used: %s", fallback_model, reason)
            return
        yield route

    def _fallback_route(
        self,
        fallback_model: str,
        credentials: Mapping,
        prompt_messages: list[PromptMessage],
        model_parameters: dict,
        tools: list[PromptMessageTool] | None,
    ) -> tuple[tuple[str, dict] | None, str | None]:
        """Return a usable fallback route, or None and the reason it cannot be used."""

        try:
            schema = self.get_model_schema(fallback_model, credentials)
        except Exception as error:  # a malformed/custom schema must not mask the original failure
            return None, f"its schema could not be read ({type(error).__name__})"
        if schema is None:
            return None, "the model ID is not in this provider's model list"

        features = {
            getattr(feature, "value", str(feature))
            for feature in (schema.features or [])
        }
        if tools and not (features & {"tool-call", "multi-tool-call"}):
            return None, "it does not support tool calls"
        if self._prompt_has_multimodal_content(prompt_messages) and "vision" not in features:
            return None, "it does not support multimodal input"

        fallback_credentials = self._augment_credentials(fallback_model, credentials)
        try:
            context_size = int(fallback_credentials.get("context_size") or 0)
        except (TypeError, ValueError):
            context_size = 0

        if context_size > 0:
            try:
                prompt_tokens = super().get_num_tokens(
                    fallback_model,
                    fallback_credentials,
                    prompt_messages,
                    tools,
                )
            except Exception as error:
                return None, f"its context window could not be verified ({type(error).__name__})"

            # Include the requested output budget when the caller supplied one.
            # Dify normally enforces the primary model's context before calling
            # us; the fallback may be smaller, so re-check before switching.
            requested_output = 0
            for key in ("max_tokens", "max_completion_tokens"):
                value = model_parameters.get(key)
                if isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0:
                    requested_output = max(requested_output, int(value))
            if prompt_tokens + requested_output > context_size:
                return None, (
                    f"the request needs {prompt_tokens + requested_output} tokens "
                    f"but its context window is {context_size}"
                )

        return (fallback_model, fallback_credentials), None

    @staticmethod
    def _prompt_has_multimodal_content(prompt_messages: list[PromptMessage]) -> bool:
        for message in prompt_messages:
            content = getattr(message, "content", None)
            if not isinstance(content, list):
                continue
            for part in content:
                if isinstance(part, dict):
                    kind = part.get("type")
                else:
                    kind = getattr(part, "type", None)
                kind = getattr(kind, "value", kind)
                if kind is not None and str(kind) != "text":
                    return True
        return False

    def _invoke_blocking(
        self,
        candidates: Generator[tuple[str, dict], None, None],
        prompt_messages: list[PromptMessage],
        parameters: dict,
        tools: list[PromptMessageTool] | None,
        stop: list[str] | None,
        user: str | None,
        max_retries: int,
    ) -> LLMResult:
        last_error: BaseException | None = None
        remaining_wait = WAIT_BUDGET_SECONDS

        for candidate_model, candidate_credentials in candidates:
            for attempt in range(max_retries + 1):
                try:
                    return super()._invoke(
                        candidate_model,
                        candidate_credentials,
                        prompt_messages,
                        dict(parameters),
                        tools,
                        stop,
                        False,
                        user,
                    )
                except Exception as error:
                    last_error = error
                    disposition = classify_failure(error)
                    if disposition is FailureDisposition.FATAL:
                        raise
                    if disposition is FailureDisposition.FALLBACK:
                        break
                    if attempt >= max_retries:
                        break

                    wait = retry_delay(attempt)
                    if wait > remaining_wait:
                        break
                    logger.info(
                        "Tiangang model %s failed transiently; retrying in %.1fs (%d/%d)",
                        candidate_model,
                        wait,
                        attempt + 1,
                        max_retries,
                    )
                    time.sleep(wait)
                    remaining_wait -= wait

        if last_error is None:
            raise RuntimeError("No Tiangang model route was attempted")
        raise last_error

    def _invoke_stream(
        self,
        candidates: Generator[tuple[str, dict], None, None],
        prompt_messages: list[PromptMessage],
        parameters: dict,
        tools: list[PromptMessageTool] | None,
        stop: list[str] | None,
        user: str | None,
        max_retries: int,
    ) -> Generator[LLMResultChunk, None, None]:
        last_error: BaseException | None = None
        remaining_wait = WAIT_BUDGET_SECONDS

        for candidate_model, candidate_credentials in candidates:
            for attempt in range(max_retries + 1):
                produced_output = False
                upstream = None
                try:
                    upstream = super()._invoke(
                        candidate_model,
                        candidate_credentials,
                        prompt_messages,
                        dict(parameters),
                        tools,
                        stop,
                        True,
                        user,
                    )
                    for chunk in upstream:
                        produced_output = True
                        yield chunk
                    return
                except Exception as error:
                    # Once any chunk has been delivered, replaying the request
                    # could duplicate text shown to the user. Surface the error.
                    if produced_output:
                        raise
                    last_error = error
                    disposition = classify_failure(error)
                    if disposition is FailureDisposition.FATAL:
                        raise
                    if disposition is FailureDisposition.FALLBACK:
                        break
                    if attempt >= max_retries:
                        break

                    wait = retry_delay(attempt)
                    if wait > remaining_wait:
                        break
                    logger.info(
                        "Tiangang model %s failed transiently before output; retrying in %.1fs (%d/%d)",
                        candidate_model,
                        wait,
                        attempt + 1,
                        max_retries,
                    )
                    time.sleep(wait)
                    remaining_wait -= wait
                finally:
                    # Release an unread/subscribed HTTP response if this
                    # attempt is abandoned for a retry or fallback.
                    if upstream is not None:
                        close = getattr(upstream, "close", None)
                        if close is not None:
                            try:
                                close()
                            except Exception:
                                pass

        if last_error is None:
            raise RuntimeError("No Tiangang model route was attempted")
        raise last_error

    def get_num_tokens(
        self,
        model: str,
        credentials: dict,
        prompt_messages: list[PromptMessage],
        tools: list[PromptMessageTool] | None = None,
    ) -> int:
        return super().get_num_tokens(
            model,
            self._augment_credentials(model, credentials),
            prompt_messages,
            tools,
        )

    def validate_credentials(self, model: str, credentials: dict) -> None:
        super().validate_credentials(model, self._augment_credentials(model, credentials))

    def _augment_credentials(self, model: str, credentials: Mapping) -> dict:
        """Merge predefined model declaration properties into credentials.

        The base class expects `mode` (and reads `context_size`) from
        credentials. The daemon only passes provider credentials
        (api_key/endpoint_url), so for predefined models we look up the model
        declaration and merge its `model_properties` in. Explicit credential
        values always win.
        """
        if "mode" in credentials:
            return dict(credentials)

        # credentials deliberately omitted: passing them would trigger the
        # customizable-model lookup, which itself requires credentials["mode"].
        schema = self.get_model_schema(model)
        if schema and schema.model_properties:
            # pydantic deserializes model_properties keys into ModelPropertyKey
            # enum objects; the base class reads them with plain string keys.
            merged = {
                (k.value if isinstance(k, Enum) else str(k)): v
                for k, v in schema.model_properties.items()
            }
            merged.update(credentials)
            # The OAICompat base class only emits OpenAI `tools` and parses
            # `tool_calls` when this flag is `tool_call` (it defaults to
            # `no_call`). Predefined models declare the capability in their
            # `features` list, not in the provider credentials, so mirror it
            # here as well. Customizable models carry their own values from
            # the credential form and do not reach this branch.
            features = {
                (getattr(feature, "value", str(feature)))
                for feature in (schema.features or [])
            }
            if "function_calling_type" not in merged:
                merged["function_calling_type"] = (
                    "tool_call"
                    if features & {"tool-call", "multi-tool-call"}
                    else "no_call"
                )
            if "vision_support" not in merged:
                merged["vision_support"] = (
                    "support" if "vision" in features else "not_support"
                )
            return merged

        return dict(credentials)
