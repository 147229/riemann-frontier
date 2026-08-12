#!/bin/sh
set -eu

HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
RUN_RANGE=$HERE/run_range.sh
REPO_ROOT=$(git -C "$HERE" rev-parse --show-toplevel)
TMP_BASE=${TMPDIR:-/tmp}
CASE_ROOT=$(mktemp -d "$TMP_BASE/run-range-safety.XXXXXX")
REPO_SENTINEL=$(mktemp "$REPO_ROOT/.run-range-safety.XXXXXX")

cleanup() {
  rm -f "$REPO_SENTINEL" "$CASE_ROOT"/*.log \
    "$CASE_ROOT/existing/keep" "$CASE_ROOT/nested/keep" "$CASE_ROOT/keep"
  rmdir "$CASE_ROOT/existing" "$CASE_ROOT/nested" "$CASE_ROOT"
}
trap cleanup EXIT HUP INT TERM

printf 'keep\n' >"$REPO_SENTINEL"
printf 'keep\n' >"$CASE_ROOT/keep"
mkdir "$CASE_ROOT/existing" "$CASE_ROOT/nested"
printf 'keep\n' >"$CASE_ROOT/existing/keep"
printf 'keep\n' >"$CASE_ROOT/nested/keep"

assert_sentinels() {
  [ -f /bin/sh ]
  [ "$(cat "$REPO_SENTINEL")" = keep ]
  [ "$(cat "$CASE_ROOT/keep")" = keep ]
  [ "$(cat "$CASE_ROOT/existing/keep")" = keep ]
  [ "$(cat "$CASE_ROOT/nested/keep")" = keep ]
}

run_rejected() {
  label=$1
  workdir=$2
  target=$3
  log=$CASE_ROOT/$label.log
  set +e
  (cd "$workdir" && "$RUN_RANGE" priority "$target" 1) >"$log" 2>&1
  rc=$?
  set -e
  printf "case=%s command=(cd '%s' && '%s' priority '%s' 1) exit_code=%s\n" \
    "$label" "$workdir" "$RUN_RANGE" "$target" "$rc"
  if [ "$rc" -ne 64 ]; then
    sed -n '1,80p' "$log" >&2
    printf 'expected contract exit 64 for case %s, got %s\n' "$label" "$rc" >&2
    exit 1
  fi
  assert_sentinels
}

assert_sentinels
run_rejected filesystem_root "$CASE_ROOT" /
[ ! -e /run-range-safety-must-not-create ]
run_rejected root_parent_new / run-range-safety-must-not-create
[ ! -e /run-range-safety-must-not-create ]
run_rejected checkout_root "$CASE_ROOT" "$REPO_ROOT"
run_rejected empty "$CASE_ROOT" ""
run_rejected dot "$CASE_ROOT" .
run_rejected dotdot "$CASE_ROOT/nested" ..
run_rejected traversal "$CASE_ROOT" nested/../escape
run_rejected absolute_new "$CASE_ROOT" "$CASE_ROOT/new-absolute"
run_rejected missing_parent "$CASE_ROOT" missing/child
run_rejected existing_directory "$CASE_ROOT" existing
assert_sentinels
printf 'safety regression: all unsafe targets rejected; all sentinels preserved\n'
