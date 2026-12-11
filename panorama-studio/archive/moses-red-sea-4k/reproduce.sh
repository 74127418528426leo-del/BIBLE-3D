#!/usr/bin/env bash
# Rebuild derived working files; never overwrite the immutable archived images/.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
PYTHON="${PYTHON:-python3}"
JOBS="${JOBS:-1}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p work_moses_4k/{base,refs,final,deliver}
"$PYTHON" work_moses_4k/base/assemble.py
"$PYTHON" work_moses_4k/restore_4k.py prepare
# A single worker is safer on lower-RAM computers.
printf '%s\n' 01 02 03 04 05 06 07 08 | xargs -P "$JOBS" -I '{}' "$PYTHON" work_moses_4k/restore_4k.py '{}'
"$PYTHON" work_moses_4k/patch_detail.py
"$PYTHON" work_moses_4k/export.py
echo "Rebuilt working output: work_moses_4k/deliver/ (originals untouched)."
