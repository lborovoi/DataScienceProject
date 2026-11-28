# Homework 1 — GPU Media Worker
Production AI Agents for Generative Media, DataTalks.Club × Nebius, 2026.

## Creative idea
Watercolor illustrations of a pelican beside a veterinarian for a wildlife rescue center. This experiment explores accessible visual storytelling about wildlife rehabilitation using one prompt and ten different seeds.

## Measured execution
Local Windows Python process, NVIDIA RTX A500 Laptop GPU (4 GB VRAM), sequential CPU offload. No Nebius Job, Endpoint or DevLab was used.

- Model: stable-diffusion-v1-5/stable-diffusion-v1-5
- Python: 3.12.0; PyTorch: 2.14.1+cu126
- Ten images, 512×512, 20 steps, guidance 7.5, seeds 42–51
- One model load for all ten images
- Median generation: 26.617608 s
- Mean generation: 28.11639953 s
- Startup including imports: 16.167337 s
- Model load and setup: 10.7648051 s
- Total elapsed: 308.5729366 s
- Peak PyTorch allocated GPU memory: 1.1729374 GiB

Generation timing includes pipeline processing and CUDA synchronization, excludes PNG saving. Startup measures the script's imports and setup, not cloud provisioning. Model loading used the local cache; initial model download is excluded. All ten safety flags were false; this is not a quality assessment.

## Cost estimate — explicitly a proxy
At the measured local speed, projected generation plus fixed startup/load time for 1,000 images:
(16.167337 + 10.7648051 + 1000 × 28.11639953) / 3600 = 7.81759213 hours.

An illustrative cloud configuration rate of approximately $1.55/hour gives $12.1173 per 1,000, or $0.01212 per image. This is NOT measured L40S performance, an actual cloud bill, or an estimate of laptop electricity/depreciation cost. RTX A500 and L40S are not equivalent GPUs. The pricing proxy is provisional pending instructor guidance for local hardware.

Reference: https://docs.nebius.com/compute/resources/pricing (checked 2026-11-28).
Example L40S Intel configuration in eu-north1: GPU $1.35/h + 8 vCPU × $0.012/h + 32 GiB × $0.0032/h = $1.5484/h, rounded to $1.55. Storage, taxes and transfer excluded.

## Files
- summary.json: original uploaded run summary
- timings.csv: original uploaded per-image measurements
- homework1.py: reconstructed runnable version of the script supplied for this experiment; the original executed file has not been uploaded
- requirements.txt: library requirements; only the measured PyTorch version was recorded, other versions were not captured

The ten generated PNG files are on the author's computer and have not been uploaded here. The earlier test image is a separate run, not part of this measured batch.

## Reproduction
Install a compatible CUDA PyTorch build and the requirements. Run python homework1.py.
The script expects model files already cached; download the public model first if necessary.
The course accepts local runs, but its execution dropdown currently only lists Endpoint, DevLab and Job. Instructor clarification is pending; no cloud execution is claimed.
