"""Shared helpers for the Tiangang AI Dify plugin test suite."""

import sys
from pathlib import Path

import yaml

# The Dify SDK monkey-patches ssl/gevent at import time. It must be imported
# before requests/urllib3, otherwise urllib3 keeps unpatched SSL references and
# TLS handshakes fail with RecursionError.
try:
    import dify_plugin  # noqa: F401

    SDK_AVAILABLE = True
except ImportError:  # pragma: no cover - SDK is a test dependency
    SDK_AVAILABLE = False

PLUGIN_DIR = Path(__file__).resolve().parents[1]
MODELS_DIR = PLUGIN_DIR / "models"
LLM_DIR = MODELS_DIR / "llm"
EMBEDDING_DIR = MODELS_DIR / "text_embedding"
RERANK_DIR = MODELS_DIR / "rerank"
PACKAGE = PLUGIN_DIR / "dist" / "tiangang-ai-0.1.0.difypkg"

if str(PLUGIN_DIR) not in sys.path:
    sys.path.insert(0, str(PLUGIN_DIR))

# Model capability matrix agreed with the product owner.
EXPECTED_LLM = {
    "kimi-k3",
    "kimi-k3.1-pro",
    "kimi-k3.1-pro-highspeed",
    "kimi-k2.6",
    "deepseek-v4-pro",
    "deepseek-v4-pro-0813",
    "deepseek-v4-flash",
    "deepseek-v4-flash-0731",
    "deepseek-v4.1-flash",
    "deepseek-v4.1-flash-1017",
    "qwen4-max",
    "qwen3.8-max",
    "qwen3.8-27b",
    "qwen3.7-max",
    "qwen3.7-plus",
    "glm-5.4",
    "glm-5.3",
    "glm-5.3-flash",
    "glm-5.2",
    "minimax-m2.5",
}

EXPECTED_VISION = {
    "kimi-k3",
    "kimi-k3.1-pro",
    "kimi-k3.1-pro-highspeed",
    "kimi-k2.6",
    "deepseek-v4.1-flash",
    "deepseek-v4.1-flash-1017",
    "qwen4-max",
    "qwen3.7-max",
    "qwen3.7-plus",
    "qwen3.8-max",
    "qwen3.8-27b",
    "glm-5.4",
    "glm-5.3-flash",
}

EXPECTED_EMBEDDING = {"qwen3.7-text-embedding"}
EXPECTED_RERANK = {"qwen3-rerank"}

FORBIDDEN_PACKAGE_PATTERNS = (
    "__pycache__",
    ".pyc",
    ".DS_Store",
    ".env",
    ".git/",
)


def load_yaml(path):
    with open(path, encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def load_model_docs(directory):
    """Return {path: parsed yaml} for every model declaration in a directory."""
    return {
        path: load_yaml(path)
        for path in sorted(directory.glob("*.yaml"))
        if path.name != "_position.yaml"
    }


def load_position(directory):
    position_file = directory / "_position.yaml"
    if not position_file.exists():
        return []
    return load_yaml(position_file) or []


def sdk_available():
    return SDK_AVAILABLE
