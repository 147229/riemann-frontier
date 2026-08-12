from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path


class ClaimReviewSeparationTests(unittest.TestCase):
    def test_review_contract_requires_independence_fields(self):
        schema_path = Path(__file__).resolve().parents[1] / "schema/review.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        independence = schema["properties"]["independence"]
        self.assertIn("different_from_author", independence["required"])
        self.assertIn("clean_checkout", independence["required"])
        self.assertIn("author_hidden_reasoning_shared", independence["required"])

    def test_git_history_not_repo_copy_is_declared_code_archive(self):
        policy_path = Path(__file__).resolve().parents[1] / "docs/storage-policy.md"
        policy = policy_path.read_text(encoding="utf-8").lower()
        self.assertIn("git history already preserves", policy)
        self.assertIn("archive the transferable experience, not the broken code", policy)


if __name__ == "__main__":
    unittest.main()

