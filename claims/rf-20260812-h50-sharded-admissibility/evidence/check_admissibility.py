#!/usr/bin/env python3
"""Create and merge deterministic admissibility-check shards."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

CLAIM_ID = "rf-20260812-h50-sharded-admissibility"
SCHEMA_VERSION = "1.0.0"
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
MERGE_CONTRACT_CASES = (
    "positive",
    "missing-cover",
    "overlap",
    "cross-commit",
    "cross-input",
    "altered-record",
)


def canonical_bytes(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path: Path, value: Any) -> None:
    path.write_bytes(canonical_bytes(value))


def primes_up_to(limit: int) -> list[int]:
    primes: list[int] = []
    for candidate in range(2, limit + 1):
        if all(candidate % prime for prime in primes if prime * prime <= candidate):
            primes.append(candidate)
    return primes


def parse_primes(raw: str) -> list[int]:
    try:
        values = [int(part) for part in raw.split(",") if part]
    except ValueError as exc:
        raise ValueError("primes must be a comma-separated integer list") from exc
    if not values or values != sorted(set(values)):
        raise ValueError("primes must be a nonempty strictly increasing list")
    return values


def validate_input(data: Any) -> list[int]:
    if not isinstance(data, dict) or data.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("unsupported tuple input schema")
    values = data.get("tuple")
    if not isinstance(values, list) or not all(type(value) is int for value in values):
        raise ValueError("tuple must be a list of exact integers")
    if len(values) != 50 or len(set(values)) != 50:
        raise ValueError("tuple must contain exactly 50 distinct integers")
    if values != sorted(values):
        raise ValueError("tuple must be strictly increasing")
    if values[0] != 0 or values[-1] != 246:
        raise ValueError("tuple must have minimum 0 and maximum 246")
    return values


def residue_record(values: list[int], prime: int) -> dict[str, Any]:
    residues = sorted({value % prime for value in values})
    omitted = [residue for residue in range(prime) if residue not in residues]
    return {
        "prime": prime,
        "residue_count": len(residues),
        "residues": residues,
        "omitted_residues": omitted,
        "proper_subset": len(residues) < prime,
    }


def require_commit(raw: str) -> str:
    if not SHA_RE.fullmatch(raw):
        raise ValueError("code commit must be an exact 40-character lowercase Git SHA")
    return raw


def make_shard(input_path: Path, raw_primes: str, code_commit: str, output_path: Path) -> None:
    data = load_json(input_path)
    values = validate_input(data)
    expected = set(primes_up_to(len(values)))
    primes = parse_primes(raw_primes)
    unexpected = sorted(set(primes) - expected)
    if unexpected:
        raise ValueError(f"primes outside the required finite set: {unexpected}")
    records = [residue_record(values, prime) for prime in primes]
    artifact = {
        "schema_version": SCHEMA_VERSION,
        "claim_id": CLAIM_ID,
        "artifact_type": "admissibility-shard",
        "input_sha256": sha256_file(input_path),
        "code_commit": require_commit(code_commit),
        "arithmetic": "exact Python integers and remainder",
        "deterministic": True,
        "random_seed": None,
        "primes": primes,
        "records": records,
        "all_proper_subsets": all(record["proper_subset"] for record in records),
    }
    write_json(output_path, artifact)


def validate_shard(shard: Any, values: list[int], input_sha256: str, code_commit: str) -> list[int]:
    if not isinstance(shard, dict) or shard.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("unsupported shard schema")
    required = {
        "claim_id": CLAIM_ID,
        "artifact_type": "admissibility-shard",
        "input_sha256": input_sha256,
        "code_commit": code_commit,
        "arithmetic": "exact Python integers and remainder",
        "deterministic": True,
        "random_seed": None,
    }
    for key, expected in required.items():
        if shard.get(key) != expected:
            raise ValueError(f"shard field {key} mismatch")
    primes = shard.get("primes")
    records = shard.get("records")
    if not isinstance(primes, list) or primes != sorted(set(primes)):
        raise ValueError("shard primes must be a strictly increasing list")
    expected_records = [residue_record(values, prime) for prime in primes]
    if records != expected_records:
        raise ValueError("shard residue record mismatch")
    if shard.get("all_proper_subsets") != all(record["proper_subset"] for record in expected_records):
        raise ValueError("shard verdict mismatch")
    return primes


def merge_shards(input_path: Path, code_commit: str, shard_paths: list[Path], output_path: Path) -> None:
    data = load_json(input_path)
    values = validate_input(data)
    commit = require_commit(code_commit)
    input_sha256 = sha256_file(input_path)
    expected_primes = primes_up_to(len(values))
    observed: list[int] = []
    shard_hashes: list[dict[str, str]] = []
    records: list[dict[str, Any]] = []
    for path in shard_paths:
        shard = load_json(path)
        primes = validate_shard(shard, values, input_sha256, commit)
        observed.extend(primes)
        records.extend(shard["records"])
        shard_hashes.append({"name": path.name, "sha256": sha256_file(path)})
    if len(observed) != len(set(observed)):
        raise ValueError("shard prime sets overlap")
    if sorted(observed) != expected_primes:
        raise ValueError(f"shards do not exactly cover required primes {expected_primes}")
    records.sort(key=lambda record: record["prime"])
    artifact = {
        "schema_version": SCHEMA_VERSION,
        "claim_id": CLAIM_ID,
        "artifact_type": "admissibility-merge",
        "input_sha256": input_sha256,
        "code_commit": commit,
        "arithmetic": "exact Python integers and remainder",
        "deterministic": True,
        "random_seed": None,
        "tuple_cardinality": len(values),
        "tuple_distinct": len(set(values)) == len(values),
        "tuple_minimum": min(values),
        "tuple_maximum": max(values),
        "tuple_diameter": max(values) - min(values),
        "checked_primes": expected_primes,
        "records": records,
        "shard_artifacts": sorted(shard_hashes, key=lambda item: item["name"]),
        "finite_check_passed": all(record["proper_subset"] for record in records),
        "large_prime_argument": "For every prime p > 50, at most 50 residue classes are occupied, so not all p classes are occupied.",
        "admissible": all(record["proper_subset"] for record in records),
        "error_bound": "zero; exact integer arithmetic",
    }
    write_json(output_path, artifact)


def require_test(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def run_merge_cli(
    input_path: Path, code_commit: str, shard_paths: list[Path], output_path: Path
) -> subprocess.CompletedProcess[str]:
    command = [
        sys.executable,
        str(Path(__file__).resolve()),
        "merge",
        "--input",
        str(input_path),
        "--code-commit",
        code_commit,
        "--shards",
        *(str(path) for path in shard_paths),
        "--output",
        str(output_path),
    ]
    return subprocess.run(command, text=True, capture_output=True, check=False)


def self_test(case: str) -> None:
    require_test(primes_up_to(1) == [], "prime enumeration below 2 failed")
    require_test(primes_up_to(10) == [2, 3, 5, 7], "prime enumeration failed")
    require_test(
        residue_record([0, 2], 2)["proper_subset"] is True,
        "proper-subset positive control failed",
    )
    require_test(
        residue_record([0, 1], 2)["proper_subset"] is False,
        "full-cover negative control failed",
    )
    try:
        validate_input({"schema_version": SCHEMA_VERSION, "tuple": list(range(50))})
    except ValueError as exc:
        require_test("maximum 246" in str(exc), "unexpected invalid-tuple error")
    else:
        raise AssertionError("invalid tuple was accepted")

    input_path = Path(__file__).with_name("h50-tuple.json")
    code_commit = "0" * 40
    expected_primes = primes_up_to(50)
    missing_error = f"ERROR: shards do not exactly cover required primes {expected_primes}"
    expected = {
        "positive": (0, ""),
        "missing-cover": (1, missing_error),
        "overlap": (1, "ERROR: shard prime sets overlap"),
        "cross-commit": (1, "ERROR: shard field code_commit mismatch"),
        "cross-input": (1, "ERROR: shard field input_sha256 mismatch"),
        "altered-record": (1, "ERROR: shard residue record mismatch"),
    }
    selected = MERGE_CONTRACT_CASES if case == "all" else (case,)

    with tempfile.TemporaryDirectory(prefix="rf-h50-self-test-") as raw_tmp:
        tmp = Path(raw_tmp)
        left = tmp / "left.json"
        right = tmp / "right.json"
        overlap = tmp / "overlap.json"
        make_shard(input_path, "2,3,5,7,11,13,17,19,23", code_commit, left)
        make_shard(input_path, "29,31,37,41,43,47", code_commit, right)
        make_shard(input_path, "23,29,31,37,41,43,47", code_commit, overlap)

        cross_commit = tmp / "cross-commit.json"
        cross_commit_data = load_json(right)
        cross_commit_data["code_commit"] = "1" * 40
        write_json(cross_commit, cross_commit_data)

        cross_input = tmp / "cross-input.json"
        cross_input_data = load_json(right)
        cross_input_data["input_sha256"] = "0" * 64
        write_json(cross_input, cross_input_data)

        altered_record = tmp / "altered-record.json"
        altered_record_data = load_json(right)
        altered_record_data["records"][0]["residue_count"] += 1
        write_json(altered_record, altered_record_data)

        shards_by_case = {
            "positive": [left, right],
            "missing-cover": [left],
            "overlap": [left, overlap],
            "cross-commit": [left, cross_commit],
            "cross-input": [left, cross_input],
            "altered-record": [left, altered_record],
        }

        for case_name in selected:
            output = tmp / f"{case_name}-merged.json"
            completed = run_merge_cli(input_path, code_commit, shards_by_case[case_name], output)
            expected_exit, expected_error = expected[case_name]
            actual_error = completed.stderr.rstrip("\n")
            require_test(
                completed.returncode == expected_exit,
                f"{case_name}: merge exit {completed.returncode}, expected {expected_exit}",
            )
            require_test(
                actual_error == expected_error,
                f"{case_name}: stderr {actual_error!r}, expected {expected_error!r}",
            )
            require_test(completed.stdout == "", f"{case_name}: unexpected merge stdout")
            if case_name == "positive":
                merged = load_json(output)
                require_test(merged.get("admissible") is True, "positive merge was not admissible")
                require_test(
                    merged.get("checked_primes") == expected_primes,
                    "positive merge did not cover the required primes",
                )
            print(
                f"merge-contract {case_name}: PASS "
                f"(merge_exit_code={completed.returncode}, "
                f"expected_error={json.dumps(expected_error)})"
            )
    print("self-test: PASS")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    shard = subparsers.add_parser("shard")
    shard.add_argument("--input", required=True, type=Path)
    shard.add_argument("--primes", required=True)
    shard.add_argument("--code-commit", required=True)
    shard.add_argument("--output", required=True, type=Path)
    merge = subparsers.add_parser("merge")
    merge.add_argument("--input", required=True, type=Path)
    merge.add_argument("--code-commit", required=True)
    merge.add_argument("--shards", required=True, nargs="+", type=Path)
    merge.add_argument("--output", required=True, type=Path)
    self_test_parser = subparsers.add_parser("self-test")
    self_test_parser.add_argument(
        "--case", choices=("all", *MERGE_CONTRACT_CASES), default="all"
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        if args.command == "shard":
            make_shard(args.input, args.primes, args.code_commit, args.output)
        elif args.command == "merge":
            merge_shards(args.input, args.code_commit, args.shards, args.output)
        else:
            self_test(args.case)
    except (AssertionError, OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
