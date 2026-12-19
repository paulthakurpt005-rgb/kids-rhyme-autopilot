# Free compute feasibility — ACE-Step 1.5

Reviewed: 2026-12-20

## Decision

**Kaggle Notebooks is the best zero-cost candidate to test first.** It provides free GPU notebook sessions, supports scheduled notebook runs (daily/weekly/monthly), and exposes a public API/CLI for pushing notebook versions and retrieving their outputs. It does not provide a permanent always-on GPU server. The intended architecture is therefore to run the whole generation job inside a Kaggle notebook/session, not to leave ACE-Step running as a remote API for GitHub Actions.

Official references:
- Kaggle Notebooks: https://www.kaggle.com/docs/notebooks
- Kaggle GPU usage: https://www.kaggle.com/docs/efficient-gpu-usage
- Kaggle API: https://www.kaggle.com/docs/api
- Kaggle CLI kernel reference: https://github.com/Kaggle/kaggle-cli/blob/main/skills/references/kernels.md
- ACE-Step install guide: https://github.com/ACE-Music/ACE-Step-1.5/blob/main/docs/en/INSTALL.md
- ACE-Step API guide: https://github.com/ACE-Music/ACE-Step-1.5/blob/main/docs/en/API.md

## Kaggle: verified capabilities and limits

- Kaggle documents free GPU accelerators for notebooks. Availability can be queued and the exact accelerator can vary; inspect the actual runtime instead of assuming a GPU model.
- Kaggle documents up to 12 hours per CPU/GPU notebook session, 20 GB of auto-saved notebook output, and a weekly GPU quota. Its GPU-usage guide states up to 30 GPU hours per week, subject to platform limits and availability.
- Kaggle supports scheduling notebooks daily, weekly, or monthly.
- Kaggle's official CLI can push a notebook version to run it, check status/logs, and download notebook output. This makes a GitHub Actions-to-Kaggle job technically possible, but requires the user's Kaggle API credentials stored as a secret.
- GPU access requires Kaggle account phone verification according to Kaggle staff guidance. The official free-GPU instructions do not document a payment-card or cloud-billing step; however, the user's individual signup/verification flow cannot be inspected from this repository.
- Notebook internet access must be enabled to install ACE-Step and download model weights. Account verification may be required to enable notebook internet as well.
- Sessions are temporary. A notebook schedule can start jobs, but it is not a persistent API endpoint and does not guarantee a particular GPU allocation or uninterrupted availability.

## ACE-Step compatibility assessment

- ACE-Step 1.5 requires Python 3.11–3.12 and approximately 10 GB disk for core model files.
- Its official install guide supports a self-hosted REST API (uv run acestep-api) and CPU offload.
- ACE-Step XL models require at least 12 GB VRAM with offload/quantization, or at least 20 GB without offload. The 2B turbo model is the safer fallback for smaller GPUs.
- Kaggle may expose a T4 x2 or another accelerator, but the two GPUs' VRAM must not be assumed to combine into one memory pool. The notebook must inspect nvidia-smi and benchmark the actual assigned device.
- ACE-Step explicitly lists Hindi (hi) among supported vocal languages. This matches the user's successful manual Hindi sample test, but the self-hosted model still needs its own Hindi benchmark.

**Conclusion:** Kaggle is technically plausible for an initial self-hosted ACE-Step test. XL may fit only if the actual GPU and offload/quantization configuration meet the model's memory requirements. This has not yet been run on Kaggle, so compatibility is not claimed as proven.

## Alternatives checked

| Service | Free provision | Why it is not the first choice |
|---|---|---|
| Kaggle Notebooks | Free GPU notebook quota; up to 12-hour sessions; notebook scheduling and CLI/API | Best candidate. Temporary, quota-limited; phone verification; no permanent server. |
| Google Colab Free | Free GPU access with dynamic, unpublished limits; up to 12-hour sessions | Google states free resources are not guaranteed and specifically warns that content-generation web UIs and remote-control/web-UI patterns are commonly terminated or disallowed. Not a reliable unattended host for ACE-Step's web UI. |
| Hugging Face ZeroGPU | Free accounts get 5 GPU minutes/day; RTX Pro 6000 Blackwell allocation; hosted Spaces | Excellent GPU hardware but only 5 free GPU minutes/day per free account; hosting requires an account in good standing at least 30 days old and Gradio SDK compatibility. Not enough confidence for four daily outputs and a full video pipeline. |
| CPU-only runtime | ACE-Step supports CPU inference | Official guide says it is significantly slower. Not a realistic first choice for four daily songs plus 3D rendering. |

## Safe implementation sequence

1. Create/verify a Kaggle account and confirm that a free GPU accelerator and notebook internet are available. Do not enter payment details or enable billing.
2. Run a diagnostic notebook that records Python version, GPU model/VRAM, disk, internet access and available quota.
3. Install the pinned ACE-Step 1.5 revision and run one short English and one short Hindi test with the same self-hosted API client used by this repository.
4. Benchmark XL with offload first only if actual VRAM is sufficient; otherwise test the 2B Turbo configuration. Save raw MP3s and generation metadata as notebook outputs.
5. Human-review the generated tracks. Do not set production approval automatically.
6. Only after a stable run, package the generation pipeline into a scheduled Kaggle notebook. Treat the Kaggle API token as a secret; never commit it.
7. Keep YouTube publishing disabled until both audio and genuinely expressive 3D animation pass human review.

## Current verified project status

- ACE-Step API client code is integrated into the rebuild branch and its request flow matches the official REST API's documented task submission, polling, and audio-download endpoints.
- GitHub Actions run 50529099679 for commit 2ad10fabb6132c82cea0b4b03003037676fca2b9 completed successfully, including unit tests and preflight.
- This CI success does not test model installation, GPU availability, audio quality, or 3D render quality.
- The user-approved ACE-Step XL English/Hindi samples were generated through the hosted website, not through this self-hosted API client.
- No Kaggle account/runtime has been accessed from this project, so no Kaggle execution result is claimed.
- Public publishing, production approval, and scheduled automation remain disabled.
