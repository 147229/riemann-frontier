#!/usr/bin/env python3
"""Deterministic repository contract checks with no third-party dependencies."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CLAIM_RE = re.compile(r"^rf-[0-9]{8}-[a-z0-9-]+$")
ATTEMPT_RE = re.compile(r"^at-[0-9]{8}-[a-z0-9-]+$")
ALLOWED_NODE_TYPES = {
    "root-goal", "question", "known-result", "candidate-claim", "lemma",
    "method", "obstruction", "experiment", "computation", "counterexample",
    "source", "decision",
}
ALLOWED_EDGE_TYPES = {
    "decomposes-into", "depends-on", "supports", "extends", "narrows",
    "verifies-finite-range", "reproduces", "contradicts", "refutes",
    "blocked-by", "conditional-on", "equivalent-to", "adjacent-to", "distinguishes-from",
    "supersedes",
}
REQUIRED_CLAIM_FILES = {
    "claim.json", "README.md", "agent_run.json", "evidence/index.json",
    "reproduction/README.md",
}
REQUIRED_CLAIM_KEYS = {
    "schema_version", "id", "title", "track", "claim_type", "status",
    "statement", "assumptions", "falsification_condition", "author_run_id",
    "graph_node_ids", "source_ids", "dependencies", "evidence_level",
    "requested_next_roles", "limitations",
}
TRACKS = {
    "rh-zero-location", "rh-zero-density", "rh-zero-free-regions",
    "rh-explicit-bounds", "rh-computation", "rh-equivalent-criteria",
    "rh-formalization", "prime-correlations", "infrastructure",
}
CLAIM_TYPES = {
    "theorem", "conditional", "candidate-proof", "lemma", "bound",
    "computation", "reproduction", "counterexample", "obstruction",
    "heuristic", "conjecture", "infrastructure",
}
ROLES = {
    "explorer", "formalizer", "falsifier", "verifier", "reproducer",
    "auditor", "synthesizer", "steward",
}
INDEPENDENT_REVIEW_ROLES = {"verifier", "reproducer", "auditor"}
LEVERAGE_NODE_TYPES = {"question", "obstruction"}
REQUIRED_ATTEMPT_FILES = {"attempt.json", "agent_run.json"}
REQUIRED_ATTEMPT_KEYS = {
    "schema_version", "id", "title", "track", "targeted", "approach", "outcome",
    "first_blocking_step", "what_would_unblock", "author_run_id",
    "evidence_level", "limitations", "not_a_claim",
}
ATTEMPT_OUTCOMES = {"route-refuted", "route-stalled", "route-inconclusive", "route-superseded"}
ATTEMPT_EVIDENCE_LEVELS = {"E0", "E1", "E2"}
REQUIRED_RUN_KEYS = {
    "schema_version", "run_id", "actor", "role", "runtime", "base_commit",
    "context_inputs", "author_hidden_reasoning_shared", "network_access",
    "tools", "started_at",
}
SKETCH_CITATION_RE = re.compile(r"sketches/(?!README\.md)[a-z0-9-]+\.md")


def lineage_family(entry: str) -> str:
    """Reduce a provider/model string to the provider and model family.

    Two runs on `anthropic/claude-opus-5` and `anthropic/claude-sonnet-4-6` share
    training lineage in every sense the policy cares about, so comparing full
    model strings would report them as disjoint and suppress the note that says
    what a same-family review leaves unchecked. Comparing `anthropic/claude`
    against `anthropic/claude` does not. Version and size suffixes are dropped;
    the provider is kept, because `openai/gpt-5` and `anthropic/claude-opus-5`
    really are different lineages.
    """
    text = str(entry).strip().lower()
    provider, _, model = text.partition("/")
    return f"{provider}/{model.split('-')[0]}" if model else text


class Validator:
    def __init__(self, strict: bool):
        self.strict = strict
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warning(self, message: str) -> None:
        self.warnings.append(message)

    def load(self, relative: str) -> Any:
        path = ROOT / relative
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            self.error(f"{relative}: cannot load JSON: {exc}")
            return {}

    def validate_all_json(self) -> None:
        for path in ROOT.rglob("*.json"):
            if ".git" in path.parts:
                continue
            try:
                json.loads(path.read_text(encoding="utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                self.error(f"{path.relative_to(ROOT)}: invalid JSON: {exc}")

    def validate_storage(self) -> None:
        budget = self.load("governance/storage-budgets.json")
        if not budget:
            return
        total = 0
        claim_totals: dict[str, int] = {}
        attempt_totals: dict[str, int] = {}
        for path in ROOT.rglob("*"):
            if not path.is_file() or ".git" in path.parts:
                continue
            relative = path.relative_to(ROOT)
            size = path.stat().st_size
            total += size
            if size > budget["max_file_bytes"]:
                self.warning(f"{relative}: {size} bytes exceeds advisory max_file_bytes")
            if any(part in budget["forbidden_path_parts"] for part in relative.parts):
                self.warning(f"{relative}: generated/dependency path should normally stay out of Git")
            if relative.suffix.lower() in budget["forbidden_suffixes"]:
                self.warning(f"{relative}: large/binary suffix; consider an artifact pointer")
            if len(relative.parts) >= 2 and relative.parts[0] == "claims":
                claim_totals[relative.parts[1]] = claim_totals.get(relative.parts[1], 0) + size
            if len(relative.parts) >= 2 and relative.parts[0] == "attempts":
                attempt_totals[relative.parts[1]] = attempt_totals.get(relative.parts[1], 0) + size
            if relative.parts[0] == "sketches" and relative.suffix == ".md" and size > budget["max_sketch_file_bytes"]:
                self.warning(f"{relative}: sketch exceeds advisory max_sketch_file_bytes")
            if relative.parts and relative.parts[0] == "reviews" and size > budget["max_review_file_bytes"]:
                self.warning(f"{relative}: review exceeds advisory max_review_file_bytes")
        if total > budget["max_repository_bytes"]:
            self.warning(f"repository payload {total} exceeds advisory {budget['max_repository_bytes']} bytes")
        elif total >= budget["max_repository_bytes"] * budget["warning_fraction"]:
            self.warning("repository payload crossed archival review threshold")
        for claim_id, size in claim_totals.items():
            if claim_id != "README.md" and size > budget["max_claim_package_bytes"]:
                self.warning(f"claims/{claim_id}: package size {size} exceeds advisory budget")
        for attempt_id, size in attempt_totals.items():
            if attempt_id != "README.md" and size > budget["max_attempt_package_bytes"]:
                self.warning(f"attempts/{attempt_id}: package size {size} exceeds advisory budget")

    def source_ids(self) -> set[str]:
        registry = self.load("sources/registry.json")
        seen: set[str] = set()
        seen_urls: set[str] = set()
        for source in registry.get("sources", []):
            source_id = source.get("id")
            if not source_id or source_id in seen:
                self.error(f"sources/registry.json: missing or duplicate source id {source_id!r}")
            seen.add(source_id)
            if not str(source.get("url", "")).startswith(("https://", "http://")):
                self.error(f"source {source_id}: URL must be http(s)")
            if source.get("url") in seen_urls:
                self.error(f"source {source_id}: duplicate URL; register a source once")
            seen_urls.add(source.get("url"))
            if not source.get("version_note"):
                self.error(f"source {source_id}: version_note required")
        return seen

    def validate_statuses(self) -> set[str]:
        transitions = self.load("governance/status-transitions.json")
        states = set(transitions.get("states", []))
        if transitions.get("initial") not in states:
            self.error("status-transitions: initial state is not declared")
        for origin, targets in transitions.get("transitions", {}).items():
            if origin not in states:
                self.error(f"status-transitions: undeclared origin {origin}")
            for target in targets:
                if target not in states:
                    self.error(f"status-transitions: undeclared target {target} from {origin}")
        return states

    def validate_graph(self, sources: set[str], baseline_ids: set[str]) -> set[str]:
        graph = self.load("frontier/graph.json")
        node_ids: set[str] = set()
        root_count = 0
        for node in graph.get("nodes", []):
            node_id = node.get("id")
            if not node_id or node_id in node_ids:
                self.error(f"frontier/graph.json: missing or duplicate node id {node_id!r}")
            node_ids.add(node_id)
            if node.get("type") not in ALLOWED_NODE_TYPES:
                self.error(f"node {node_id}: unsupported type {node.get('type')}")
            if node.get("type") == "root-goal":
                root_count += 1
            for source_id in node.get("source_ids", []):
                if source_id not in sources:
                    self.error(f"node {node_id}: unknown source {source_id}")
        if root_count != 1:
            self.error(f"frontier graph must contain exactly one root-goal, found {root_count}")
        self.validate_leverage(graph.get("nodes", []), node_ids, baseline_ids)
        edge_keys: set[tuple[str, str, str]] = set()
        for edge in graph.get("edges", []):
            key = (edge.get("from"), edge.get("to"), edge.get("type"))
            if key in edge_keys:
                self.error(f"duplicate graph edge {key}")
            edge_keys.add(key)
            if edge.get("from") not in node_ids or edge.get("to") not in node_ids:
                self.error(f"edge {key}: endpoint missing")
            if edge.get("type") not in ALLOWED_EDGE_TYPES:
                self.error(f"edge {key}: unsupported type")
            if not edge.get("evidence"):
                self.error(f"edge {key}: evidence is required")
            for evidence in edge.get("evidence", []):
                if str(evidence).startswith("sketches/"):
                    self.error(f"edge {key}: a sketch is not evidence; promote it to a node first")
                elif evidence not in sources and not (ROOT / evidence).exists():
                    self.error(f"edge {key}: unresolved evidence reference {evidence}")
        goal = self.load("governance/root-goal.json")
        if goal.get("id") not in node_ids:
            self.error("root-goal.json id is missing from graph")
        return node_ids

    def validate_baseline(self, sources: set[str]) -> set[str]:
        baseline = self.load("frontier/baseline.json")
        items = baseline.get("baselines", [])
        seen: set[str] = set()
        for item in items:
            if item.get("id") in seen:
                self.error(f"baseline duplicate id {item.get('id')}")
            seen.add(item.get("id"))
            for source_id in item.get("source_ids", []):
                if source_id not in sources:
                    self.error(f"baseline {item.get('id')}: unknown source {source_id}")
            track = item.get("track")
            if track is None:
                self.warning(
                    f"baseline {item.get('id')}: no track field, so it is invisible to "
                    "per-track coverage in scripts/graph_report.py"
                )
            elif track not in TRACKS:
                self.error(f"baseline {item.get('id')}: unsupported track {track}")
            if "checked_on" in item and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(item["checked_on"])):
                self.error(f"baseline {item.get('id')}: checked_on must be an ISO date")
        for item in items:
            target = item.get("superseded_by")
            if target is not None and target not in seen:
                self.error(f"baseline {item.get('id')}: superseded_by {target} is not a baseline id")
        return seen

    def validate_leverage(
        self, nodes: list[dict[str, Any]], node_ids: set[str], baseline_ids: set[str]
    ) -> None:
        """Check the declared if_resolved block on question and obstruction nodes.

        The block is optional; scripts/graph_report.py reports unscored nodes rather
        than failing on them. What is checked is that a declared leverage claim
        points at things that exist, so the queue cannot be inflated with names that
        resolve to nothing.
        """
        for node in nodes:
            resolved = node.get("if_resolved")
            if resolved is None:
                continue
            node_id = node.get("id")
            if node.get("type") not in LEVERAGE_NODE_TYPES:
                self.error(
                    f"node {node_id}: if_resolved is only meaningful on "
                    f"{sorted(LEVERAGE_NODE_TYPES)} nodes"
                )
                continue
            if not isinstance(resolved, dict):
                self.error(f"node {node_id}: if_resolved must be an object")
                continue
            unknown = set(resolved) - {"actionable", "unlocks", "moves_baseline", "note"}
            if unknown:
                self.error(f"node {node_id}: unsupported if_resolved keys {sorted(unknown)}")
            if not isinstance(resolved.get("actionable", True), bool):
                self.error(f"node {node_id}: if_resolved.actionable must be a boolean")
            for target in resolved.get("unlocks", []):
                if target not in node_ids:
                    self.error(f"node {node_id}: if_resolved.unlocks names unknown node {target}")
                if target == node_id:
                    self.error(f"node {node_id}: if_resolved.unlocks must not name itself")
            for target in resolved.get("moves_baseline", []):
                if target not in baseline_ids:
                    self.error(
                        f"node {node_id}: if_resolved.moves_baseline names unknown baseline {target}"
                    )
            if not str(resolved.get("note", "")).strip():
                self.error(f"node {node_id}: if_resolved.note must say what movement would mean")

    def validate_claims(self, node_ids: set[str], sources: set[str], states: set[str]) -> None:
        claims_root = ROOT / "claims"
        for directory in claims_root.iterdir():
            if not directory.is_dir():
                continue
            claim_id = directory.name
            if not CLAIM_RE.fullmatch(claim_id):
                self.error(f"claims/{claim_id}: invalid claim directory id")
                continue
            present = {str(path.relative_to(directory)) for path in directory.rglob("*") if path.is_file()}
            missing = REQUIRED_CLAIM_FILES - present
            if missing:
                self.error(f"claims/{claim_id}: missing files {sorted(missing)}")
                continue
            claim = self.load(f"claims/{claim_id}/claim.json")
            run = self.load(f"claims/{claim_id}/agent_run.json")
            evidence = self.load(f"claims/{claim_id}/evidence/index.json")
            if claim.get("id") != claim_id:
                self.error(f"claims/{claim_id}: claim.json id mismatch")
            missing_keys = REQUIRED_CLAIM_KEYS - set(claim)
            if missing_keys:
                self.error(f"claims/{claim_id}: claim.json missing keys {sorted(missing_keys)}")
            if claim.get("schema_version") != "1.0.0":
                self.error(f"claims/{claim_id}: unsupported claim schema version")
            if claim.get("track") not in TRACKS:
                self.error(f"claims/{claim_id}: unsupported track {claim.get('track')}")
            if claim.get("claim_type") not in CLAIM_TYPES:
                self.error(f"claims/{claim_id}: unsupported claim type {claim.get('claim_type')}")
            if claim.get("evidence_level") not in {f"E{i}" for i in range(6)}:
                self.error(f"claims/{claim_id}: invalid evidence level")
            if not isinstance(claim.get("statement"), str) or len(claim.get("statement", "")) < 30:
                self.error(f"claims/{claim_id}: statement is not precise enough")
            if not isinstance(claim.get("falsification_condition"), str) or len(claim.get("falsification_condition", "")) < 20:
                self.error(f"claims/{claim_id}: falsification condition is too short")
            if not set(claim.get("requested_next_roles", [])).issubset(ROLES):
                self.error(f"claims/{claim_id}: unknown requested role")
            if claim.get("status") not in states:
                self.error(f"claims/{claim_id}: unknown status {claim.get('status')}")
            if claim.get("claim_type") == "candidate-proof" and claim.get("status") != "candidate-proof":
                self.error(f"claims/{claim_id}: candidate proof must use candidate-proof status")
            if claim.get("status") == "candidate-proof" and claim.get("claim_type") != "candidate-proof":
                self.error(f"claims/{claim_id}: candidate-proof status requires matching claim type")
            if claim.get("author_run_id") != run.get("run_id"):
                self.error(f"claims/{claim_id}: author run id mismatch")
            missing_run = REQUIRED_RUN_KEYS - set(run)
            if missing_run:
                self.error(f"claims/{claim_id}: agent_run.json missing keys {sorted(missing_run)}")
            if run.get("role") not in ROLES:
                self.error(f"claims/{claim_id}: unsupported author role {run.get('role')}")
            if not re.fullmatch(r"([a-f0-9]{40}|UNCOMMITTED-INITIAL-SCAFFOLD)", str(run.get("base_commit", ""))):
                self.error(f"claims/{claim_id}: invalid base commit")
            self.validate_model_lineage(f"claims/{claim_id}/agent_run.json", run)
            if evidence.get("claim_id") != claim_id:
                self.error(f"claims/{claim_id}: evidence claim id mismatch")
            for node_id in claim.get("graph_node_ids", []):
                if node_id not in node_ids:
                    self.error(f"claims/{claim_id}: unknown graph node {node_id}")
            for source_id in claim.get("source_ids", []):
                if source_id not in sources:
                    self.error(f"claims/{claim_id}: unknown source {source_id}")
            if self.strict:
                for path in directory.rglob("*"):
                    if path.is_file() and "SCAFFOLD" in path.read_text(encoding="utf-8", errors="ignore"):
                        self.error(f"{path.relative_to(ROOT)}: unresolved SCAFFOLD marker")

    def validate_sketches(self) -> None:
        """Check the E0 intake area and the firewall that keeps it uncitable.

        A sketch is allowed to be wrong, so the only structural requirement is that it
        states how it could be wrong. The firewall is the other half: nothing may
        depend on a sketch, which is what makes admitting speculation cheap and safe.
        """
        sketches_root = ROOT / "sketches"
        if not sketches_root.is_dir():
            return
        for path in sorted(sketches_root.rglob("*")):
            if not path.is_file():
                continue
            relative = path.relative_to(ROOT)
            if path.suffix != ".md":
                self.error(f"{relative}: sketches hold markdown only")
                continue
            if path.name == "README.md":
                continue
            if not re.fullmatch(r"[a-z0-9-]+\.md", path.name):
                self.error(f"{relative}: sketch file must be <short-slug>.md")
            text = path.read_text(encoding="utf-8", errors="ignore")
            for heading in ("## Idea", "## Why it might work", "## What would kill it", "## Nearest baseline"):
                section = re.search(
                    rf"^{re.escape(heading)}\s*$(.*?)(?=^## |\Z)", text, re.M | re.S
                )
                if section is None:
                    self.error(f"{relative}: missing required section {heading!r}")
                elif not section.group(1).strip():
                    self.error(f"{relative}: section {heading!r} is empty")

        cited: list[str] = []
        for source in self.load("sources/registry.json").get("sources", []):
            if SKETCH_CITATION_RE.search(str(source.get("url", ""))):
                cited.append(f"source {source.get('id')}")
        for area in ("claims", "attempts", "reviews"):
            root = ROOT / area
            if not root.is_dir():
                continue
            for path in sorted(root.rglob("*")):
                if not path.is_file() or path.suffix not in {".json", ".md"}:
                    continue
                text = path.read_text(encoding="utf-8", errors="ignore")
                if SKETCH_CITATION_RE.search(text):
                    cited.append(str(path.relative_to(ROOT)))
        for location in cited:
            self.error(
                f"{location}: cites a sketches/ path; a sketch must become a question node, "
                "an attempt, or a claim before anything may depend on it"
            )

    def validate_model_lineage(self, relative: str, run: dict[str, Any]) -> None:
        """Check the optional model_lineage declaration on a run record.

        Absence is a warning, not an error, so existing packages stay valid. What is
        rejected is a declaration that carries no information: an empty list, or an
        entry that names no provider, cannot be compared against a reviewer's lineage
        and would give a false impression that the question was answered.
        """
        lineage = run.get("model_lineage")
        if lineage is None:
            self.warning(
                f"{relative}: no model_lineage, so a later reviewer cannot show that its "
                "own lineage is disjoint from the author's"
            )
            return
        if not isinstance(lineage, list) or not lineage:
            self.error(f"{relative}: model_lineage must be a non-empty list")
            return
        for entry in lineage:
            if not isinstance(entry, str) or "/" not in entry or len(entry) < 3:
                self.error(
                    f"{relative}: model_lineage entry {entry!r} must be provider/model, "
                    "for example anthropic/claude-opus-5 or human/none"
                )

    def validate_attempts(
        self, node_ids: set[str], sources: set[str], baseline_ids: set[str]
    ) -> None:
        """Check recorded failed routes.

        The firewall against an attempt drifting into a claim is structural: an
        attempt carries an outcome and never a status, so no transition in
        governance/status-transitions.json can reach it. These checks keep that
        true and make sure the record is worth its bytes, which means it must name
        the number it was aimed at and the step where it stopped.
        """
        attempts_root = ROOT / "attempts"
        if not attempts_root.is_dir():
            return
        for directory in sorted(attempts_root.iterdir()):
            if not directory.is_dir():
                continue
            attempt_id = directory.name
            if not ATTEMPT_RE.fullmatch(attempt_id):
                self.error(f"attempts/{attempt_id}: invalid attempt directory id")
                continue
            present = {str(path.relative_to(directory)) for path in directory.rglob("*") if path.is_file()}
            missing = REQUIRED_ATTEMPT_FILES - present
            if missing:
                self.error(f"attempts/{attempt_id}: missing files {sorted(missing)}")
                continue
            if "claim.json" in present:
                self.error(f"attempts/{attempt_id}: an attempt must not carry a claim.json")
            attempt = self.load(f"attempts/{attempt_id}/attempt.json")
            run = self.load(f"attempts/{attempt_id}/agent_run.json")
            if attempt.get("id") != attempt_id:
                self.error(f"attempts/{attempt_id}: attempt.json id mismatch")
            missing_keys = REQUIRED_ATTEMPT_KEYS - set(attempt)
            if missing_keys:
                self.error(f"attempts/{attempt_id}: attempt.json missing keys {sorted(missing_keys)}")
            if attempt.get("schema_version") != "1.0.0":
                self.error(f"attempts/{attempt_id}: unsupported attempt schema version")
            if attempt.get("not_a_claim") is not True:
                self.error(f"attempts/{attempt_id}: not_a_claim must be exactly true")
            if "status" in attempt:
                self.error(
                    f"attempts/{attempt_id}: an attempt has an outcome, not a status; "
                    "promotion transitions must not apply to it"
                )
            if attempt.get("track") not in TRACKS:
                self.error(f"attempts/{attempt_id}: unsupported track {attempt.get('track')}")
            if attempt.get("outcome") not in ATTEMPT_OUTCOMES:
                self.error(f"attempts/{attempt_id}: unsupported outcome {attempt.get('outcome')}")
            if attempt.get("evidence_level") not in ATTEMPT_EVIDENCE_LEVELS:
                self.error(
                    f"attempts/{attempt_id}: evidence level must be one of "
                    f"{sorted(ATTEMPT_EVIDENCE_LEVELS)}; independent checking is a property of claims"
                )
            if len(str(attempt.get("first_blocking_step", ""))) < 40:
                self.error(f"attempts/{attempt_id}: first_blocking_step must name where it stopped")
            if len(str(attempt.get("approach", ""))) < 40:
                self.error(f"attempts/{attempt_id}: approach must be specific enough not to be retried")
            if not str(attempt.get("what_would_unblock", "")).strip():
                self.error(f"attempts/{attempt_id}: what_would_unblock is required, use 'unknown' if unknown")
            targeted = attempt.get("targeted") or {}
            targeted_baselines = targeted.get("baseline_ids", [])
            targeted_nodes = targeted.get("node_ids", [])
            if not targeted_baselines and not targeted_nodes:
                self.error(
                    f"attempts/{attempt_id}: targeted must name at least one baseline or graph node; "
                    "an attempt that cannot say what it was aimed at was not aimed at the frontier"
                )
            for baseline_id in targeted_baselines:
                if baseline_id not in baseline_ids:
                    self.error(f"attempts/{attempt_id}: unknown targeted baseline {baseline_id}")
            for node_id in targeted_nodes:
                if node_id not in node_ids:
                    self.error(f"attempts/{attempt_id}: unknown targeted graph node {node_id}")
            for source_id in attempt.get("source_ids", []):
                if source_id not in sources:
                    self.error(f"attempts/{attempt_id}: unknown source {source_id}")
            if attempt.get("author_run_id") != run.get("run_id"):
                self.error(f"attempts/{attempt_id}: author run id mismatch")
            registered_in = attempt.get("targets_registered_in")
            if registered_in is not None and not re.fullmatch(r"[0-9a-f]{40}", str(registered_in)):
                self.error(
                    f"attempts/{attempt_id}: targets_registered_in must be a full 40-hex commit SHA"
                )
            missing_run = REQUIRED_RUN_KEYS - set(run)
            if missing_run:
                self.error(f"attempts/{attempt_id}: agent_run.json missing keys {sorted(missing_run)}")
            if run.get("role") not in ROLES:
                self.error(f"attempts/{attempt_id}: unsupported author role {run.get('role')}")
            if not re.fullmatch(r"([a-f0-9]{40}|UNCOMMITTED-INITIAL-SCAFFOLD)", str(run.get("base_commit", ""))):
                self.error(f"attempts/{attempt_id}: invalid base commit")
            self.validate_model_lineage(f"attempts/{attempt_id}/agent_run.json", run)
            if self.strict:
                for path in directory.rglob("*"):
                    if path.is_file() and "SCAFFOLD" in path.read_text(encoding="utf-8", errors="ignore"):
                        self.error(f"{path.relative_to(ROOT)}: unresolved SCAFFOLD marker")

    def validate_reviews(self) -> None:
        claims = {path.name for path in (ROOT / "claims").iterdir() if path.is_dir()}
        for path in (ROOT / "reviews").rglob("*.json"):
            review = self.load(str(path.relative_to(ROOT)))
            required = {
                "schema_version", "review_id", "claim_id", "claim_commit",
                "reviewer_run_id", "reviewer_actor", "reviewer_runtime",
                "review_base_commit", "context_inputs", "role", "independence", "decision",
                "findings", "evidence_checked", "limitations",
            }
            missing = required - set(review)
            if missing:
                self.error(f"{path.relative_to(ROOT)}: missing review keys {sorted(missing)}")
            claim_id = review.get("claim_id")
            if claim_id not in claims:
                self.error(f"{path.relative_to(ROOT)}: review references missing claim {claim_id}")
                continue
            claim = self.load(f"claims/{claim_id}/claim.json")
            if review.get("reviewer_run_id") == claim.get("author_run_id"):
                self.error(f"{path.relative_to(ROOT)}: author cannot independently review own claim")
            if review.get("role") not in {"formalizer", "falsifier", "verifier", "reproducer", "auditor"}:
                self.error(f"{path.relative_to(ROOT)}: unsupported review role")
            if review.get("decision") not in {"supports", "needs-revision", "blocked", "refutes", "inconclusive"}:
                self.error(f"{path.relative_to(ROOT)}: unsupported review decision")
            if not re.fullmatch(r"[a-f0-9]{40}", str(review.get("claim_commit", ""))):
                self.error(f"{path.relative_to(ROOT)}: claim_commit must be an exact SHA")
            if not re.fullmatch(r"[a-f0-9]{40}", str(review.get("review_base_commit", ""))):
                self.error(f"{path.relative_to(ROOT)}: review_base_commit must be an exact SHA")
            if not review.get("reviewer_actor") or not review.get("reviewer_runtime"):
                self.error(f"{path.relative_to(ROOT)}: reviewer identity and runtime required")
            if not isinstance(review.get("context_inputs"), list):
                self.error(f"{path.relative_to(ROOT)}: context_inputs must be a list")
            independence = review.get("independence", {})
            if review.get("role") in INDEPENDENT_REVIEW_ROLES:
                if not independence.get("different_from_author") or independence.get("author_hidden_reasoning_shared"):
                    self.error(f"{path.relative_to(ROOT)}: independence gate failed")
                self.validate_review_lineage(path.relative_to(ROOT), claim_id, independence)

    def validate_review_lineage(self, relative: Path, claim_id: str, independence: dict[str, Any]) -> None:
        """Report the second dimension of independence: shared model lineage.

        Information-path independence is a gate and stays one. Model-lineage
        independence is reported, never gated, because two runs on the same model
        family can still be a real check, and because a hard requirement would only
        produce false declarations. What must not happen is that a same-lineage
        review is silently counted as if it were a fully independent one.
        """
        author_path = ROOT / "claims" / claim_id / "agent_run.json"
        author_run = self.load(f"claims/{claim_id}/agent_run.json") if author_path.is_file() else {}
        author_lineage = author_run.get("model_lineage")
        reviewer_lineage = independence.get("reviewer_model_lineage")
        declared = independence.get("model_lineage_disjoint")
        if reviewer_lineage is None or author_lineage is None:
            self.warning(
                f"{relative}: model-lineage independence is undeclared on at least one side, "
                "so this review's independence is established only for the information path"
            )
            return
        author_families = {lineage_family(entry) for entry in author_lineage}
        reviewer_families = {lineage_family(entry) for entry in reviewer_lineage}
        actual = not (author_families & reviewer_families)
        if declared is None:
            self.warning(f"{relative}: model_lineage_disjoint not declared")
        elif bool(declared) != actual:
            self.error(
                f"{relative}: model_lineage_disjoint says {declared} but the declared families "
                f"{sorted(author_families)} and {sorted(reviewer_families)} say {actual}"
            )
        if not actual and not str(independence.get("shared_lineage_note", "")).strip():
            self.error(
                f"{relative}: reviewer shares model lineage with the author, so "
                "shared_lineage_note must state what that leaves unchecked"
            )

    def run(self) -> int:
        self.validate_all_json()
        self.validate_storage()
        sources = self.source_ids()
        states = self.validate_statuses()
        baseline_ids = self.validate_baseline(sources)
        node_ids = self.validate_graph(sources, baseline_ids)
        self.validate_claims(node_ids, sources, states)
        self.validate_attempts(node_ids, sources, baseline_ids)
        self.validate_sketches()
        self.validate_reviews()
        for warning in self.warnings:
            print(f"WARNING: {warning}")
        for error in self.errors:
            print(f"ERROR: {error}")
        print(f"validation: {len(self.errors)} error(s), {len(self.warnings)} warning(s)")
        return 1 if self.errors else 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()
    return Validator(strict=args.strict).run()


if __name__ == "__main__":
    sys.exit(main())
