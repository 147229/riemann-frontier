"""Negative-path tests for the frontier instrumentation contracts.

The existing suite checks that the repository as committed passes. These check that
the new rules actually reject what they claim to reject, which is the only way a gate
is worth having.
"""

from __future__ import annotations

import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_validator_module():
    spec = importlib.util.spec_from_file_location("validate_repo", ROOT / "scripts/validate_repo.py")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def load_json(relative: str):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


class DeclaredLeverageTests(unittest.TestCase):
    def setUp(self):
        self.module = load_validator_module()

    def check(self, nodes, node_ids=("q-a", "q-b"), baseline_ids=("b-a",)):
        validator = self.module.Validator(strict=True)
        validator.validate_leverage(nodes, set(node_ids), set(baseline_ids))
        return validator.errors

    def test_accepts_a_resolvable_declaration(self):
        errors = self.check([
            {"id": "q-a", "type": "question", "if_resolved": {
                "unlocks": ["q-b"], "moves_baseline": ["b-a"], "note": "why this matters"}},
        ])
        self.assertEqual(errors, [])

    def test_rejects_unknown_unlocked_node(self):
        errors = self.check([
            {"id": "q-a", "type": "question", "if_resolved": {
                "unlocks": ["q-does-not-exist"], "moves_baseline": [], "note": "n"}},
        ])
        self.assertTrue(any("unknown node" in e for e in errors), errors)

    def test_rejects_unknown_moved_baseline(self):
        errors = self.check([
            {"id": "q-a", "type": "question", "if_resolved": {
                "unlocks": [], "moves_baseline": ["b-nope"], "note": "n"}},
        ])
        self.assertTrue(any("unknown baseline" in e for e in errors), errors)

    def test_rejects_self_unlock(self):
        errors = self.check([
            {"id": "q-a", "type": "question", "if_resolved": {
                "unlocks": ["q-a"], "moves_baseline": [], "note": "n"}},
        ])
        self.assertTrue(any("itself" in e for e in errors), errors)

    def test_rejects_empty_note(self):
        errors = self.check([
            {"id": "q-a", "type": "question", "if_resolved": {
                "unlocks": ["q-b"], "moves_baseline": [], "note": "   "}},
        ])
        self.assertTrue(any("note" in e for e in errors), errors)

    def test_rejects_leverage_on_a_known_result(self):
        errors = self.check([
            {"id": "q-a", "type": "known-result", "if_resolved": {
                "unlocks": [], "moves_baseline": ["b-a"], "note": "n"}},
        ])
        self.assertTrue(any("only meaningful" in e for e in errors), errors)

    def test_rejects_unsupported_key(self):
        errors = self.check([
            {"id": "q-a", "type": "question", "if_resolved": {
                "unlocks": [], "moves_baseline": ["b-a"], "note": "n", "priority": 9}},
        ])
        self.assertTrue(any("unsupported if_resolved keys" in e for e in errors), errors)


class ModelLineageTests(unittest.TestCase):
    def setUp(self):
        self.module = load_validator_module()

    def run_lineage(self, run):
        validator = self.module.Validator(strict=True)
        validator.validate_model_lineage("x/agent_run.json", run)
        return validator.errors, validator.warnings

    def test_absent_lineage_warns_and_does_not_fail(self):
        errors, warnings = self.run_lineage({"runtime": "r"})
        self.assertEqual(errors, [])
        self.assertTrue(warnings)

    def test_empty_lineage_is_an_error(self):
        errors, _ = self.run_lineage({"model_lineage": []})
        self.assertTrue(errors)

    def test_entry_without_provider_is_an_error(self):
        errors, _ = self.run_lineage({"model_lineage": ["claude-opus-5"]})
        self.assertTrue(any("provider/model" in e for e in errors), errors)

    def test_well_formed_lineage_passes(self):
        errors, warnings = self.run_lineage({"model_lineage": ["anthropic/claude-opus-5"]})
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_same_provider_family_is_not_disjoint(self):
        family = self.module.lineage_family
        self.assertEqual(
            family("anthropic/claude-opus-5"), family("anthropic/claude-sonnet-4-6")
        )

    def test_different_providers_are_disjoint(self):
        family = self.module.lineage_family
        self.assertNotEqual(family("anthropic/claude-opus-5"), family("openai/gpt-5"))
        self.assertNotEqual(family("anthropic/claude-opus-5"), family("human/none"))


class SketchFirewallTests(unittest.TestCase):
    def test_a_sketch_path_is_recognised_as_a_citation(self):
        module = load_validator_module()
        pattern = module.SKETCH_CITATION_RE
        self.assertTrue(pattern.search("see sketches/lambda-interval-narrowing.md"))
        self.assertTrue(pattern.search('{"note": "from sketches/an-idea.md"}'))

    def test_the_contract_file_and_prose_are_not_citations(self):
        pattern = load_validator_module().SKETCH_CITATION_RE
        self.assertIsNone(pattern.search("sketches/README.md defines the area"))
        self.assertIsNone(pattern.search("nothing in sketches/ may be cited"))

    def test_no_area_that_can_be_depended_on_cites_a_sketch(self):
        module = load_validator_module()
        for area in ("claims", "attempts", "reviews"):
            for path in (ROOT / area).rglob("*"):
                if path.is_file():
                    text = path.read_text(encoding="utf-8", errors="ignore")
                    self.assertIsNone(module.SKETCH_CITATION_RE.search(text), path)
        graph = load_json("frontier/graph.json")
        for edge in graph["edges"]:
            for evidence in edge["evidence"]:
                self.assertFalse(str(evidence).startswith("sketches/"))

    def test_readme_documents_the_required_sections(self):
        text = (ROOT / "sketches/README.md").read_text(encoding="utf-8")
        for heading in ("## Idea", "## Why it might work", "## What would kill it", "## Nearest baseline"):
            self.assertIn(heading, text)


class AttemptContractTests(unittest.TestCase):
    def test_attempts_carry_an_outcome_and_never_a_status(self):
        states = set(load_json("governance/status-transitions.json")["states"])
        decisions = set(load_json("schema/review.schema.json")["properties"]["decision"]["enum"])
        module = load_validator_module()
        self.assertFalse(module.ATTEMPT_OUTCOMES & states)
        self.assertFalse(module.ATTEMPT_OUTCOMES & decisions)
        for path in (ROOT / "attempts").rglob("attempt.json"):
            attempt = json.loads(path.read_text(encoding="utf-8"))
            self.assertNotIn("status", attempt)
            self.assertIs(attempt["not_a_claim"], True)
            self.assertIn(attempt["outcome"], module.ATTEMPT_OUTCOMES)

    def test_attempts_cap_out_below_independent_verification(self):
        module = load_validator_module()
        self.assertEqual(module.ATTEMPT_EVIDENCE_LEVELS, {"E0", "E1", "E2"})

    def test_every_attempt_names_something_it_was_aimed_at(self):
        baseline_ids = {item["id"] for item in load_json("frontier/baseline.json")["baselines"]}
        node_ids = {node["id"] for node in load_json("frontier/graph.json")["nodes"]}
        for path in (ROOT / "attempts").rglob("attempt.json"):
            attempt = json.loads(path.read_text(encoding="utf-8"))
            targeted = attempt["targeted"]
            self.assertTrue(targeted["baseline_ids"] or targeted["node_ids"], path)
            self.assertLessEqual(set(targeted["baseline_ids"]), baseline_ids)
            self.assertLessEqual(set(targeted["node_ids"]), node_ids)

    def test_attempt_schema_forbids_a_status_field(self):
        schema = load_json("schema/attempt.schema.json")
        self.assertFalse(schema["additionalProperties"])
        self.assertNotIn("status", schema["properties"])
        self.assertEqual(schema["properties"]["not_a_claim"]["const"], True)


class BaselineTrackTests(unittest.TestCase):
    def test_every_baseline_declares_a_known_track(self):
        module = load_validator_module()
        for item in load_json("frontier/baseline.json")["baselines"]:
            self.assertIn(item["track"], module.TRACKS, item["id"])

    def test_every_primary_rh_track_is_reported(self):
        spec = importlib.util.spec_from_file_location("graph_report", ROOT / "scripts/graph_report.py")
        report = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(report)
        module = load_validator_module()
        self.assertEqual(set(report.TRACKS), module.TRACKS)
        self.assertLessEqual(set(report.RH_TRACKS), module.TRACKS)
        self.assertNotIn("prime-correlations", report.RH_TRACKS)

    def test_the_rh_equivalence_baseline_does_not_claim_progress(self):
        baselines = {item["id"]: item for item in load_json("frontier/baseline.json")["baselines"]}
        entry = baselines["rh-equiv-lambda-equals-zero"]
        self.assertIn("scope_warning", entry)
        self.assertNotIn("proves", entry["statement"].lower())
        self.assertIn("does not make it easier", entry["scope_warning"])


class SchemaDriftTests(unittest.TestCase):
    """Keep the hand-written checks and the published schemas saying the same thing.

    `scripts/validate_repo.py` carries no third-party dependency by design, so the
    JSON Schemas are documentation that nothing executes. That is tolerable only if
    the two cannot drift apart silently: a schema loosened without the validator is
    a gate that looks enforced and is not.
    """

    def setUp(self):
        self.module = load_validator_module()
        self.attempt_schema = load_json("schema/attempt.schema.json")

    def test_attempt_outcomes_match_the_schema(self):
        self.assertEqual(
            self.module.ATTEMPT_OUTCOMES,
            set(self.attempt_schema["properties"]["outcome"]["enum"]),
        )

    def test_attempt_evidence_cap_matches_the_schema(self):
        self.assertEqual(
            self.module.ATTEMPT_EVIDENCE_LEVELS,
            set(self.attempt_schema["properties"]["evidence_level"]["enum"]),
        )

    def test_required_attempt_keys_match_the_schema(self):
        self.assertEqual(
            self.module.REQUIRED_ATTEMPT_KEYS, set(self.attempt_schema["required"])
        )

    def test_tracks_match_the_schema(self):
        self.assertEqual(
            self.module.TRACKS, set(self.attempt_schema["properties"]["track"]["enum"])
        )

    def test_every_schema_property_the_validator_reads_is_declared(self):
        source = (ROOT / "scripts/validate_repo.py").read_text(encoding="utf-8")
        for field in ("targets_registered_in", "not_a_claim", "first_blocking_step"):
            self.assertIn(field, self.attempt_schema["properties"], field)
            self.assertIn(field, source, field)


if __name__ == "__main__":
    unittest.main()
