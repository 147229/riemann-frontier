#!/bin/sh
# Shard (0, T_MAX] into equal-height blocks and certify each block in its own process.
#
# usage: run_range.sh <strategy> <outdir> <parallelism>
#   strategy     priority | global   (refinement order; does not change what is certified)
#   outdir       new relative directory under an existing, non-root parent
#   parallelism  concurrent worker processes
#
# Override the range for a smaller smoke test, for example:
#   BLOCK_HEIGHT=1000 N_BLOCKS=2 ./run_range.sh priority blocks 2
# Set PYTHON to choose an interpreter; it must have python-flint installed.
set -eu

die() {
  printf 'run_range.sh: %s\n' "$1" >&2
  exit 64
}

is_positive_integer() {
  case $1 in
    ''|*[!0-9]*|0) return 1 ;;
    *) return 0 ;;
  esac
}

[ "$#" -eq 3 ] || die "expected exactly: <strategy> <outdir> <parallelism>"

HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PYTHON=${PYTHON:-python3}
STRATEGY=$1
OUTDIR=$2
JOBS=$3
BLOCK_HEIGHT=${BLOCK_HEIGHT:-1000}
N_BLOCKS=${N_BLOCKS:-100}

case $STRATEGY in
  priority|global) ;;
  *) die "strategy must be priority or global" ;;
esac
is_positive_integer "$JOBS" || die "parallelism must be a positive integer"
is_positive_integer "$BLOCK_HEIGHT" || die "BLOCK_HEIGHT must be a positive integer"
is_positive_integer "$N_BLOCKS" || die "N_BLOCKS must be a positive integer"

# OUTDIR is creation-only.  It must be a relative, normalized path whose parent
# already exists.  Existing files, directories, and symlinks are rejected; the
# driver never clears or reuses caller-owned output.
case $OUTDIR in
  ''|/*|.|..|./*|../*|*/./*|*/../*|*//*|*/|*[!A-Za-z0-9_./-]*)
    die "outdir must be a normalized relative path to a new directory"
    ;;
esac

PARENT=${OUTDIR%/*}
if [ "$PARENT" = "$OUTDIR" ]; then
  PARENT=.
fi
LEAF=${OUTDIR##*/}
[ -d "$PARENT" ] || die "outdir parent must already exist"
PARENT=$(CDPATH= cd -- "$PARENT" && pwd -P) || die "cannot resolve outdir parent"
[ "$PARENT" != / ] || die "outdir parent must not be the filesystem root"
OUTDIR=$PARENT/$LEAF
[ ! -e "$OUTDIR" ] && [ ! -L "$OUTDIR" ] || die "outdir must not already exist"
mkdir -- "$OUTDIR" || die "could not create outdir"

export BLOCK_HEIGHT HERE OUTDIR PYTHON STRATEGY
seq 0 $((N_BLOCKS - 1)) | xargs -P "$JOBS" -n 1 sh -c '
  block=$1
  lo=$((block * BLOCK_HEIGHT))
  hi=$((lo + BLOCK_HEIGHT))
  name=$(printf "%08d" "$lo")
  "$PYTHON" "$HERE/verify_block.py" --t-lo "$lo" --t-hi "$hi" --refine "$STRATEGY" \
      --out "$OUTDIR/block_$name.json"
' sh
