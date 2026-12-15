"""Ensure the shared model catalog and the Dify plugin declarations agree."""

import sys
import unittest
from pathlib import Path

import yaml

from helpers import (
    EXPECTED_TOKEN_PLAN,
    LLM_DIR,
    PLUGIN_DIR,
    load_model_docs,
)

REPO_ROOT = PLUGIN_DIR
CATALOG_PATH = REPO_ROOT / "model-catalog" / "models.yaml"
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from validate_model_catalog import validate_catalog  # noqa: E402

TYPE_DIRS = {
    "llm": LLM_DIR,
}


class TestModelCatalog(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = yaml.safe_load(CATALOG_PATH.read_text(encoding="utf-8"))
        cls.active_models = [
            model for model in cls.catalog["models"] if model.get("status") == "active"
        ]
        cls.plugin_models = {}
        for model_type, directory in TYPE_DIRS.items():
            for doc in load_model_docs(directory).values():
                cls.plugin_models[doc["model"]] = (model_type, doc)

    def test_catalog_is_structurally_valid(self):
        self.assertEqual(validate_catalog(self.catalog), [])

    def test_catalog_and_plugin_model_sets_match(self):
        catalog_ids = {model["id"] for model in self.active_models}
        plugin_ids = set(self.plugin_models)
        self.assertEqual(catalog_ids - plugin_ids, set(), "catalog models missing from plugin")
        self.assertEqual(plugin_ids - catalog_ids, set(), "plugin models missing from catalog")

    def test_catalog_metadata_matches_plugin_declarations(self):
        for model in self.active_models:
            model_id = model["id"]
            with self.subTest(model=model_id):
                plugin_type, doc = self.plugin_models[model_id]
                self.assertEqual(model["type"], plugin_type)
                self.assertEqual(model["type"], doc["model_type"])
                self.assertEqual(
                    int(model["context_size"]),
                    int(doc["model_properties"]["context_size"]),
                )
                self.assertEqual(set(model["features"]), set(doc.get("features") or []))
                self.assertEqual(model["label"]["en_US"], doc["label"]["en_US"])
                self.assertEqual(model["label"]["zh_Hans"], doc["label"]["zh_Hans"])

    def test_ignored_entries_do_not_collide_with_active_models(self):
        active_ids = {model["id"] for model in self.active_models}
        ignored_ids = {
            entry["id"] for entry in self.catalog["ignored"] if "id" in entry
        }
        ignored_prefixes = {
            entry["prefix"] for entry in self.catalog["ignored"] if "prefix" in entry
        }
        self.assertEqual(active_ids & ignored_ids, set())
        for model_id in active_ids:
            for prefix in ignored_prefixes:
                self.assertFalse(model_id.startswith(prefix), f"{model_id} matches ignored prefix {prefix}")

    def test_catalog_endpoint_urls_are_https(self):
        for name, url in self.catalog["endpoints"].items():
            with self.subTest(endpoint=name):
                self.assertTrue(url.startswith("https://"), url)

    def test_catalog_token_plan_model_set(self):
        plan_ids = {
            model["id"]
            for model in self.active_models
            if "token-plan" in model.get("endpoints", [])
        }
        self.assertEqual(plan_ids, EXPECTED_TOKEN_PLAN)


if __name__ == "__main__":
    unittest.main()
