from collections.abc import Generator, Mapping
from enum import Enum

from dify_plugin.entities.model.llm import LLMResult, LLMResultChunk
from dify_plugin.entities.model.message import PromptMessage, PromptMessageTool
from dify_plugin.interfaces.model.openai_compatible import llm as oai_compat_llm


class TiangangLLM(oai_compat_llm.OAICompatLargeLanguageModel):
    """Large Language Model implementation for Tiangang AI.

    The OAICompat base class reads `mode` (and uses `context_size`) directly
    from credentials. For predefined models those values live in the model
    declaration (`model_properties`), not in credentials, so we merge them in
    before delegating to the base class. Customizable models already carry
    `mode` in their own credentials and are left untouched.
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
        return super()._invoke(
            model,
            self._augment_credentials(model, credentials),
            prompt_messages,
            model_parameters,
            tools,
            stop,
            stream,
            user,
        )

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
