# Homework 2 — Media Agent

Leah Borovoi | DataTalks.Club × Nebius, Production AI Agents for Generative Media

## Current results

| Question | Answer | Evidence / status |
|---|---:|---|
| Q1: Endpoint tool calls | Not measured (provisional choice: 3) | GPU experiment not run |
| Q2: Job images | Not measured (provisional choice: 4) | GPU experiment not run; agent behavior can vary |
| Q3: USD/image | Not measured (provisional choice: $0.03) | No Job timing available; this is an estimate, not a measured cost |
| Q4: short-brief PASS count | **2 / 3** | Verified saved notebook output |
| Q5: verdicts matching reference | **15 / 15** | Verified saved notebook output, no errors |
| Q6: saved reviews | **2** | Verified saved notebook output; both RETRY; `card.clips is None` |

Q1–Q3 were blocked by unavailable Nebius AI Cloud credits/billing activation. Provisional choices are explicitly unverified and must not be interpreted as observed results.

## What was observed

With the short brief in Q4, the judge accepted the compliant illustration and the illustration with a signature; it rejected the image containing a child. The short brief did not forbid text.

With the full brief in Q5, each fixture was reviewed independently five times. All five verdicts for each fixture agreed with its reference: PASS for the compliant illustration, RETRY for the child, RETRY for the signature. Pairwise agreement was 1.0 for each fixture. This small check does not establish performance on new images.

In Q6, both first-batch fixtures were rejected (a person and readable signature). The final state held two reviews and no video. The preserved trace shows generation, two image reviews, and a second generation request refused by the one-batch limit; no video-generation tool call appears.

## Files and evidence provenance

- `results.json`: Q4–Q6 results extracted from saved outputs in the author's uploaded notebook.
- `03-homework2-gpu.ipynb`: author's uploaded notebook for Q1–Q3; setup was attempted, GPU experiments were not run.
- `04-homework2-judge.ipynb`: author's executed notebook, preserving Q4–Q6 results and Q6 tool-call trace. Setup/debug installation cells removed; literal API key replaced with hidden input before publication. Separate raw audit files were not provided.
- Python helper files, `pyproject.toml` and `uv.lock`: execution setup.

The notebooks adapt the [official course source](https://github.com/DataTalksClub/production-ai-agents-for-media-generation/tree/d112231262c1a4f5ba9ed019e3cf940101e073f8/02-multi-agent-media-workflows). Source revision: `d112231262c1a4f5ba9ed019e3cf940101e073f8`.

The original `judge-fixtures/` images and replay video are provided in the prepared course bundle and are not included in this initial code upload. Copy that folder alongside these notebooks before executing them.

## Execution

Use Python 3.12 or 3.13 in a dedicated environment:
```bash
uv sync --locked --extra notebooks --no-install-project
```

For GPU experiments, use a supported Linux/macOS environment with configured Nebius CLI, S3 tools and the appropriate cloud permissions. Token Factory API access and AI Cloud GPU access are separate. Do not install the complete locked environment directly into a managed Colab runtime.

Keep credentials in a local `.env` or secret input, never in Git. Paid API/GPU operations are blocked by default by `hw2_audit.py`. Run selected experiment cells rather than Run All. Stop all GPU resources after execution.

The optional own-idea / Learning in Public extension is not completed in this upload.
