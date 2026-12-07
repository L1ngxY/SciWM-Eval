# Run the 177-paper Atlas evaluation on Slurm

The archive contains the final 177 text requests and their evidence, the rubric,
an offline vLLM runner, and the CPU report generator. The original PDFs and
model weights are separate. Use the cluster's existing local Qwen3.5-9B
checkpoint and an environment with CUDA and a vLLM release that supports it.
The job uses one GPU, BF16, an 8,192-token context, a 2,000-token output limit,
constrained JSON, and non-thinking mode. It needs no external model service.

## 1. Transfer and extract

In PowerShell on the workstation, run from the folder containing the archive:

```powershell
scp .\sciwm-atlas-hpc.tar.gz USER@LOGIN:~/
ssh USER@LOGIN
```

On the login node:

```bash
tar -xzf ~/sciwm-atlas-hpc.tar.gz
cd sciwm-atlas-hpc
python3 scripts/run-atlas-hpc.py --data data --validate-only
```

Use the scheduler's actual submission directory, partition, GPU resource name,
and project account. A model directory means the directory containing
`config.json` and the actual weight files. Activate the cluster's Python
environment before submitting, or export `ATLAS_PYTHON=/path/to/env/bin/python`.

## 2. Test the three cases, then submit the 177 questions

```bash
MODEL=/cluster/path/to/Qwen3.5-9B
sinfo -o '%P %G %l'
sbatch --partition=GPU_QUEUE --gres=gpu:1 run-atlas.slurm "$MODEL" smoke
squeue -u "$USER"
```

Use `--gres=gpu:a100:1` if the cluster uses that type name. Add the cluster
account or QOS flags where applicable. The smoke job is successful when
`results/smoke/atlas-summary.json` reports three cases with valid responses.
Then submit the full job:

```bash
sbatch --partition=GPU_QUEUE --gres=gpu:1 run-atlas.slurm "$MODEL" full
```

The scheduler writes `atlas-JOBID.out`. Each valid response is saved as an
individual file before aggregation. Resubmit the same command in the same
directory to resume an interrupted job. Invalid replies are kept in
`results/full/errors/`. For a smaller batch, export `ATLAS_BATCH_SIZE=1`
before resubmitting. To change model or generation settings, use a fresh
output directory so results from different configurations stay distinct.

## 3. Retrieve the result files

From the workstation:

```powershell
scp -r USER@LOGIN:~/sciwm-atlas-hpc/results/full .\atlas-server-results
```

The result folder contains `responses.jsonl`, `atlas-claims.csv`,
`atlas-conditions.csv`, `atlas-summary.json`, and `run-config.json`.
The result reports the supplied-packet evidence judgments. It does not
estimate evaluator accuracy.
