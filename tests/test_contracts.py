from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_json(relative: str):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


class RepositoryContractTests(unittest.TestCase):
    def test_validator_accepts_repository(self):
        result = subprocess.run(
            [sys.executable, "scripts/validate_repo.py", "--strict"],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_graph_ids_edges_and_sources_are_resolved(self):
        graph = load_json("frontier/graph.json")
        registry = load_json("sources/registry.json")
        node_ids = [node["id"] for node in graph["nodes"]]
        source_ids = {source["id"] for source in registry["sources"]}
        self.assertEqual(len(node_ids), len(set(node_ids)))
        self.assertEqual(sum(node["type"] == "root-goal" for node in graph["nodes"]), 1)
        for node in graph["nodes"]:
            self.assertLessEqual(set(node.get("source_ids", [])), source_ids)
        for edge in graph["edges"]:
            self.assertIn(edge["from"], node_ids)
            self.assertIn(edge["to"], node_ids)
            self.assertTrue(edge["evidence"])

    def test_rh_and_twin_primes_are_not_encoded_as_implication(self):
        graph = load_json("frontier/graph.json")
        related = [
            edge for edge in graph["edges"]
            if {edge["from"], edge["to"]} == {"q-rh-zero-location", "q-twin-primes"}
        ]
        self.assertTrue(related)
        self.assertTrue(all(edge["type"] in {"adjacent-to", "distinguishes-from"} for edge in related))

    def test_status_transition_targets_exist(self):
        contract = load_json("governance/status-transitions.json")
        states = set(contract["states"])
        self.assertIn(contract["initial"], states)
        for origin, targets in contract["transitions"].items():
            self.assertIn(origin, states)
            self.assertLessEqual(set(targets), states)
        self.assertIn("frontier-advanced", contract["automation_forbidden_promotions"])
        self.assertNotIn("RH-solved", states)
        self.assertIn("RH-solved", contract["forbidden_declarations"])

    def test_independent_review_roles_include_auditor(self):
        spec = importlib.util.spec_from_file_location("validate_repo", ROOT / "scripts/validate_repo.py")
        module = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(module)
        self.assertEqual(module.INDEPENDENT_REVIEW_ROLES, {"verifier", "reproducer", "auditor"})

    def test_claim_schema_statuses_match_governance_states(self):
        schema = load_json("schema/claim.schema.json")
        contract = load_json("governance/status-transitions.json")
        self.assertEqual(set(schema["properties"]["status"]["enum"]), set(contract["states"]))

    def test_storage_budgets_are_advisory(self):
        budgets = load_json("governance/storage-budgets.json")
        self.assertEqual(budgets["enforcement"], "advisory")
        report = subprocess.run(
            [sys.executable, "scripts/budget_report.py"], cwd=ROOT, check=False
        )
        self.assertEqual(report.returncode, 0)

    def test_new_claim_rejects_bad_ids_without_writing(self):
        spec = importlib.util.spec_from_file_location("new_claim", ROOT / "scripts/new_claim.py")
        module = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(module)
        self.assertIsNone(module.ID_RE.fullmatch("../../escape"))
        self.assertIsNotNone(module.ID_RE.fullmatch("rf-20260812-valid-claim"))

    def test_skill_evals_cover_candidate_proof_hygiene_and_scope(self):
        evals = load_json(".agents/skills/riemann-frontier/evals/evals.json")["evals"]
        self.assertEqual(len(evals), 3)
        text = " ".join(item["prompt"] + item["expected_output"] for item in evals).lower()
        self.assertIn("finite", text)
        self.assertIn("broken", text)
        self.assertIn("twin", text)

    def test_workflow_does_not_execute_pr_code_with_target_privileges(self):
        workflow = (ROOT / ".github/workflows/validate.yml").read_text(encoding="utf-8")
        self.assertNotIn("pull_request_target", workflow)
        self.assertIn("contents: read", workflow)
        self.assertIn("persist-credentials: false", workflow)
        self.assertIn("actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683", workflow)
        checkout_sha = "11bd71901bbe5b1630ceea73d27597364c9af683"
        self.assertEqual(len(checkout_sha), 40)
        self.assertIn("python3 scripts/validate_repo.py --strict", workflow)

    def test_no_dead_code_archive_directories(self):
        forbidden = {"old", "backup", "archive-code", "deprecated-code"}
        hits = []
        for path in ROOT.rglob("*"):
            if ".git" in path.parts:
                continue
            if path.is_dir() and path.name.lower() in forbidden:
                hits.append(str(path.relative_to(ROOT)))
        self.assertEqual(hits, [])


if __name__ == "__main__":
    unittest.main()
