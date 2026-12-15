from dify_plugin.interfaces.model.openai_compatible import (
    text_embedding as oai_compat_text_embedding,
)


class TiangangTextEmbedding(oai_compat_text_embedding.OAICompatEmbeddingModel):
    """Text Embedding model implementation for Tiangang AI.

    Inherits the complete OpenAI-compatible embedding implementation.
    """

    pass
