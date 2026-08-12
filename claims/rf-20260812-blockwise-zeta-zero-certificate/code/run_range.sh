#!/bin/sh
# Shard (0, T_MAX] into equal-height blocks and certify each block in its own process.
#
# usage: run_range.sh <strategy> <outdir> <parallelism>
#   strategy     priority | global   (refinement order; does not change what is certified)
#   outdir       directory to receive block_<t_lo>.json, created fresh
#   parallelism  concurrent worker processes
#
# Override the range for a smaller smoke test, for example:
#   BLOCK_HEIGHT=1000 N_BLOCKS=2 ./run_range.sh priority blocks 2
# Set PYTHON to choose an interpreter; it must have python-flint installed.
set -e
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PYTHON=${PYTHON:-python3}
STRATEGY=${1:-priority}
OUTDIR=${2:-blocks}
JOBS=${3:-8}
BLOCK_HEIGHT=${BLOCK_HEIGHT:-1000}
N_BLOCKS=${N_BLOCKS:-100}
rm -rf "$OUTDIR" && mkdir -p "$OUTDIR"
OUTDIR=$(CDPATH= cd -- "$OUTDIR" && pwd)
seq 0 $((N_BLOCKS - 1)) | xargs -P "$JOBS" -I{} sh -c '
  lo=$(( {} * '"$BLOCK_HEIGHT"' )); hi=$(( lo + '"$BLOCK_HEIGHT"' ));
  "'"$PYTHON"'" "'"$HERE"'/verify_block.py" --t-lo $lo --t-hi $hi --refine '"$STRATEGY"' \
      --out "'"$OUTDIR"'/block_$(printf "%08d" $lo).json"
'
