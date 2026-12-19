# Kaggle GPU setup for AniDastaan

## One-click import

1. Sign in to a free Kaggle account: https://www.kaggle.com/
2. Open this prepared notebook in Kaggle:
   https://www.kaggle.com/notebooks/welcome?src=https://github.com/paulthakurpt005-rgb/kids-rhyme-autopilot/blob/rebuild/3d-only-quality-gates/kaggle/ace_step_setup.ipynb
3. In the notebook editor, choose **Copy & Edit** if prompted.
4. Open **Session options** on the right. Turn **Internet ON** and select a **free GPU** accelerator (GPU T4 x2 / NvidiaTeslaT4 if available). Do not select paid hardware, add a card, or enable billing.
5. If Kaggle asks for phone verification, complete it. Restart the session after changing Internet/GPU settings.
6. Run **Run All**. The first run clones the pinned ACE-Step source, installs dependencies, downloads model weights and generates one English and one Hindi test song.
7. Listen to both audio players shown near the end of the notebook. The MP3 files are saved in the notebook output folder `ace_step_test_outputs`.

Kaggle's own documentation: https://www.kaggle.com/docs/notebooks and https://www.kaggle.com/docs/efficient-gpu-usage

## Expected time and limits

- First setup can take a while because the model and dependencies must be downloaded.
- Kaggle notebook sessions are temporary and quota-limited. Its current documentation describes 12-hour notebook sessions, 20 GB of saved working output and a weekly GPU quota that is commonly 30 hours, subject to availability.
- A successful one-time benchmark is not a permanent API server and does not guarantee four songs every day.
- If the free GPU is unavailable or the account has no quota, stop. Do not switch to paid compute or billing.

## Automated re-runs

A manual GitHub Actions workflow named **Kaggle music benchmark** is staged on the rebuild branch. Because this branch is intentionally not merged into the repository's default branch, GitHub may not show that workflow in the Actions menu yet. Do not merge the rebuild branch just to enable it. The workflow is ready for later activation after a deliberate branch review. It can then push the notebook to a private Kaggle kernel, run it, and collect the MP3 outputs as a GitHub Actions artifact. For the first benchmark, use the direct Kaggle import/run steps above.

1. Import and save the notebook once under your Kaggle account so that your account has accepted Kaggle's notebook terms.
2. In GitHub repository Settings → Secrets and variables → Actions, add:
   - `KAGGLE_USERNAME`: your Kaggle username.
   - `KAGGLE_KEY`: the API key from Kaggle Account → Settings → API.
3. Run Actions → Kaggle music benchmark → Run workflow.

Never paste the API key into chat or commit it to the repository. The workflow is manual only; it does not consume GPU quota on a daily schedule. It uses a private notebook and free GPU accelerator request. Kaggle may queue, reject, or change accelerator availability. The workflow must be rerun manually if a quota/availability error occurs.

## What remains blocked

- This notebook tests music generation only. It does not build the final 3D videos.
- The current Blender scene generator still uses prototype-level procedural characters and is not production-approved.
- Audio must be listened to and approved by a human. Model success or automated signal scores are not enough.
- YouTube upload, public publishing, and production approval remain disabled.
