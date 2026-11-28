"""Reconstructed reproduction script; original executed source not uploaded."""
import time
program_start = time.perf_counter()
import csv
import json
import statistics
from datetime import datetime
from pathlib import Path
import torch
from diffusers import StableDiffusionPipeline

MODEL = "stable-diffusion-v1-5/stable-diffusion-v1-5"
PROMPT = "Watercolor illustration for a wildlife rescue center, a pelican standing beside a female veterinarian in blue scrubs, full body view, gentle humor, simple background"
NEGATIVE_PROMPT = "text, letters, watermark, logo"
output = Path(__file__).parent / "outputs" / datetime.now().strftime("hw1_%Y%m%d_%H%M%S")
output.mkdir(parents=True, exist_ok=False)
if not torch.cuda.is_available():
    raise RuntimeError("CUDA unavailable")
gpu = torch.cuda.get_device_name(0)
startup = time.perf_counter() - program_start
start = time.perf_counter()
pipe = StableDiffusionPipeline.from_pretrained(MODEL, torch_dtype=torch.float16, use_safetensors=True, local_files_only=True)
pipe.enable_sequential_cpu_offload()
pipe.enable_attention_slicing()
torch.cuda.synchronize()
load = time.perf_counter() - start
torch.cuda.reset_peak_memory_stats()
rows = []
with (output / "timings.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["image", "seed", "generation_seconds", "save_seconds", "safety_flag"])
    writer.writeheader()
    for i in range(10):
        seed = 42 + i
        name = f"pelican_{i+1:02d}.png"
        torch.cuda.synchronize()
        start = time.perf_counter()
        result = pipe(prompt=PROMPT, negative_prompt=NEGATIVE_PROMPT, height=512, width=512, num_inference_steps=20, guidance_scale=7.5, generator=torch.Generator(device="cpu").manual_seed(seed))
        torch.cuda.synchronize()
        elapsed = time.perf_counter() - start
        start = time.perf_counter()
        result.images[0].save(output / name)
        saved = time.perf_counter() - start
        flags = getattr(result, "nsfw_content_detected", None)
        row = dict(image=name, seed=seed, generation_seconds=elapsed, save_seconds=saved, safety_flag=bool(flags[0]) if flags is not None else None)
        rows.append(row)
        writer.writerow(row)
        f.flush()
        print(f"{i+1}/10 saved: {elapsed:.2f} seconds")
times = [r["generation_seconds"] for r in rows]
summary = dict(model=MODEL, gpu=gpu, torch_version=torch.__version__, modality="image", execution="local Windows GPU with sequential CPU offload", prompt=PROMPT, negative_prompt=NEGATIVE_PROMPT, width=512, height=512, steps=20, guidance_scale=7.5, number_of_assets=len(rows), startup_seconds_including_imports=startup, model_load_and_setup_seconds=load, median_generation_seconds=statistics.median(times), mean_generation_seconds=statistics.mean(times), peak_torch_allocated_gpu_gib=torch.cuda.max_memory_allocated()/1024**3, total_elapsed_seconds=time.perf_counter()-program_start)
(output/"summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print("FINISHED", json.dumps(summary, indent=2), output, sep="\n")
