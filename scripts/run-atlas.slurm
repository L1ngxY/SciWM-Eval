#!/usr/bin/env bash
#SBATCH --job-name=sciwm-atlas
#SBATCH --output=atlas-%j.out
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=04:00:00

set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-$PWD}"

model="${1:?Usage: sbatch --partition=GPU_QUEUE --gres=gpu:1 run-atlas.slurm /path/to/Qwen3.5-9B [smoke|full]}"
mode="${2:-full}"
case "$mode" in
  smoke) selection=(--smoke) ;;
  full) selection=() ;;
  *) echo "Expected smoke or full, got: $mode" >&2; exit 2 ;;
esac

export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export PYTHONUNBUFFERED=1
echo "Mode: $mode | Host: $(hostname)"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
"${ATLAS_PYTHON:-python3}" scripts/run-atlas-hpc.py \
  --model "$model" --data data --output "results/$mode" \
  --batch-size "${ATLAS_BATCH_SIZE:-4}" --max-new-tokens "${ATLAS_OUTPUT_TOKENS:-2000}" \
  "${selection[@]}"
