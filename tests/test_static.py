"""A. Static and packaging checks (no network, no credentials)."""

import unittest
import zipfile

from helpers import (
    EMBEDDING_DIR,
    EXPECTED_EMBEDDING,
    EXPECTED_LLM,
    EXPECTED_RERANK,
    EXPECTED_VISION,
    FORBIDDEN_PACKAGE_PATTERNS,
    LLM_DIR,
    PACKAGE,
    PLUGIN_DIR,
    RERANK_DIR,
    load_model_docs,
    load_position,
    load_yaml,
    sdk_available,
)


class TestManifest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = load_yaml(PLUGIN_DIR / "manifest.yaml")

    def test_st01_required_fields(self):
        m = self.manifest
        for key in ("name", "version", "author", "type", "meta", "resource", "plugins"):
            self.assertIn(key, m)
        self.assertEqual(m["type"], "plugin")
        self.assertEqual(m["name"], "tiangang-ai")
        self.assertNotEqual(m["author"], "langgenius")
        self.assertEqual(m["version"], m["meta"]["version"])

    def test_st02_runner(self):
        runner = self.manifest["meta"]["runner"]
        self.assertEqual(runner["language"], "python")
        self.assertEqual(runner["version"], "3.12")
        self.assertEqual(runner["entrypoint"], "main")

    def test_st03_provider_yaml_declared_and_exists(self):
        providers = self.manifest["plugins"]["models"]
        self.assertGreaterEqual(len(providers), 1)
        for rel in providers:
            self.assertTrue((PLUGIN_DIR / rel).is_file(), rel)

    def test_st04_resource_permissions(self):
        model = self.manifest["resource"]["permission"]["model"]
        self.assertTrue(model["enabled"])
        for capability in ("llm", "text_embedding", "rerank"):
            self.assertTrue(model[capability], capability)


class TestProviderYaml(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.provider = load_yaml(PLUGIN_DIR / "provider" / "tiangang.yaml")

    def test_st05_model_types_and_methods(self):
        self.assertEqual(
            set(self.provider["supported_model_types"]),
            {"llm", "text-embedding", "rerank"},
        )
        methods = set(self.provider["configurate_methods"])
        self.assertIn("predefined-model", methods)
        self.assertIn("customizable-model", methods)

    def test_st06_predefined_globs_resolve(self):
        expected = {
            "llm": (len(EXPECTED_LLM), LLM_DIR),
            "text_embedding": (len(EXPECTED_EMBEDDING), EMBEDDING_DIR),
            "rerank": (len(EXPECTED_RERANK), RERANK_DIR),
        }
        for model_type, (count, directory) in expected.items():
            patterns = self.provider["models"][model_type]["predefined"]
            matched = set()
            for pattern in patterns:
                matched.update(p for p in PLUGIN_DIR.glob(pattern) if p.name != "_position.yaml")
            self.assertEqual(len(matched), count, model_type)
            self.assertTrue(all(p.parent == directory for p in matched), model_type)

    def test_st07_provider_credentials(self):
        schemas = self.provider["provider_credential_schema"]["credential_form_schemas"]
        variables = {item["variable"]: item for item in schemas}
        self.assertIn("api_key", variables)
        self.assertIn("endpoint_url", variables)
        self.assertTrue(variables["api_key"]["required"])
        self.assertTrue(variables["endpoint_url"]["required"])
        # The OAICompat base class reads credentials["endpoint_url"];
        # renaming this variable breaks every invocation.
        self.assertEqual(variables["endpoint_url"]["variable"], "endpoint_url")

    def test_st08_model_sources_exist(self):
        sources = self.provider["extra"]["python"]["model_sources"]
        self.assertGreaterEqual(len(sources), 3)
        for rel in sources:
            self.assertTrue((PLUGIN_DIR / rel).is_file(), rel)


class TestModelDeclarations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.llm_docs = load_model_docs(LLM_DIR)
        cls.embedding_docs = load_model_docs(EMBEDDING_DIR)
        cls.rerank_docs = load_model_docs(RERANK_DIR)

    def test_st09_model_ids_match_filenames_and_unique(self):
        all_paths = list(self.llm_docs) + list(self.embedding_docs) + list(self.rerank_docs)
        ids = []
        for path in all_paths:
            doc = (
                self.llm_docs.get(path)
                or self.embedding_docs.get(path)
                or self.rerank_docs.get(path)
            )
            with self.subTest(model=path.name):
                self.assertEqual(doc["model"], path.stem)
            ids.append(doc["model"])
        self.assertEqual(len(ids), len(set(ids)), "duplicate model ids")

    def test_st10_llm_matrix(self):
        models = {doc["model"]: doc for doc in self.llm_docs.values()}
        self.assertEqual(set(models), EXPECTED_LLM)
        for name, doc in models.items():
            with self.subTest(model=name):
                props = doc["model_properties"]
                self.assertEqual(props.get("mode"), "chat")
                self.assertGreater(int(props["context_size"]), 0)
                features = set(doc.get("features") or [])
                self.assertIn("tool-call", features)
                self.assertEqual("vision" in features, name in EXPECTED_VISION)

    def test_st11_features_are_valid_enums(self):
        allowed = {"tool-call", "vision"}
        for docs in (self.llm_docs, self.embedding_docs, self.rerank_docs):
            for doc in docs.values():
                with self.subTest(model=doc["model"]):
                    self.assertTrue(set(doc.get("features") or []) <= allowed)

    def test_st12_embedding_and_rerank_properties(self):
        embedding = next(iter(self.embedding_docs.values()))
        self.assertEqual(embedding["model_type"], "text-embedding")
        self.assertGreater(int(embedding["model_properties"]["context_size"]), 0)
        rerank = next(iter(self.rerank_docs.values()))
        self.assertEqual(rerank["model_type"], "rerank")
        self.assertGreater(int(rerank["model_properties"]["context_size"]), 0)

    def test_st13_positions_cover_all_models(self):
        cases = (
            (LLM_DIR, self.llm_docs),
            (EMBEDDING_DIR, self.embedding_docs),
            (RERANK_DIR, self.rerank_docs),
        )
        for directory, docs in cases:
            with self.subTest(directory=directory.name):
                position = load_position(directory)
                model_ids = [doc["model"] for doc in docs.values()]
                self.assertEqual(len(position), len(set(position)), "duplicate position entries")
                self.assertEqual(set(position), set(model_ids))
        llm_position = load_position(LLM_DIR)
        self.assertEqual(llm_position[0], "kimi-k3")

    @unittest.skipUnless(sdk_available(), "dify_plugin SDK not installed")
    def test_st14_declarations_parse_with_real_sdk(self):
        from dify_plugin.entities.model import AIModelEntity

        docs = (
            list(self.llm_docs.values())
            + list(self.embedding_docs.values())
            + list(self.rerank_docs.values())
        )
        for doc in docs:
            with self.subTest(model=doc["model"]):
                entity = AIModelEntity(**doc)
                self.assertEqual(entity.model, doc["model"])


class TestPackage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not PACKAGE.is_file():
            raise unittest.SkipTest(f"package not found: {PACKAGE}")

    def test_st15_no_forbidden_files(self):
        with zipfile.ZipFile(PACKAGE) as archive:
            names = archive.namelist()
        for name in names:
            for pattern in FORBIDDEN_PACKAGE_PATTERNS:
                if pattern.endswith("/"):
                    hit = name.startswith(pattern)
                else:
                    hit = pattern in name
                with self.subTest(file=name, pattern=pattern):
                    self.assertFalse(hit, f"forbidden entry in package: {name}")

    def test_st16_required_files_present(self):
        with zipfile.ZipFile(PACKAGE) as archive:
            names = set(archive.namelist())
        for required in (
            "manifest.yaml",
            "main.py",
            "requirements.txt",
            "README.md",
            "PRIVACY.md",
            "provider/tiangang.yaml",
            "provider/tiangang.py",
        ):
            self.assertIn(required, names)
        self.assertEqual(
            len([n for n in names if n.startswith("models/llm/") and n.endswith(".yaml")]),
            len(EXPECTED_LLM) + 1,  # models + _position.yaml
        )

    def test_st17_package_matches_source(self):
        with zipfile.ZipFile(PACKAGE) as archive:
            for rel in ("main.py", "models/llm/llm.py", "provider/tiangang.py", "manifest.yaml"):
                with self.subTest(file=rel):
                    self.assertEqual(
                        archive.read(rel),
                        (PLUGIN_DIR / rel).read_bytes(),
                        f"{rel} in package is stale",
                    )

    def test_st18_package_size(self):
        self.assertLess(PACKAGE.stat().st_size, 50 * 1024 * 1024)


if __name__ == "__main__":
    unittest.main()
