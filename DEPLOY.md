# Deployment Guide

## Hugging Face Spaces (primary)

HF Spaces runs Gradio apps natively, is free, and gives a public URL a recruiter can click. The model (~90 MB) downloads at container startup unless pre-baked.

### Steps

1. **Create a Space**
   - Go to https://huggingface.co/new-space
   - Name: `resume-fit-checker` (or your choice)
   - SDK: **Docker** (not Gradio SDK — we're mounting Gradio inside FastAPI)
   - Visibility: Public
   - Hardware: CPU Basic (free)

2. **Add your HF token as a repo secret** *(optional — only needed if model is gated)*
   - Space Settings → Repository secrets → `HF_TOKEN`

3. **Swap in the Space card README** (HF Spaces requires YAML frontmatter in `README.md` at repo root; our project README doesn't have it)
   ```bash
   # On a dedicated deploy branch so your main branch keeps the project README
   git checkout -b hf-space
   mv README.md README_PROJECT.md
   mv README_HF.md README.md
   git add -A
   git commit -m "chore: swap README for HF Space card"
   ```

4. **Push the code**
   ```bash
   # Add HF Spaces as a remote (use a token with write access as the password, or
   # configure a credential helper — HF will prompt for username/token on push)
   git remote add space https://huggingface.co/spaces/<YOUR_HF_USERNAME>/resume-fit-checker

   # Push the deploy branch to the Space's main branch
   git push --force space hf-space:main
   ```
   HF Spaces detects the Dockerfile and builds automatically. Build takes ~10–15 minutes
   (CPU torch install + model pre-bake in the image).

   You can watch build logs at:
   `https://huggingface.co/spaces/<YOUR_HF_USERNAME>/resume-fit-checker/logs/build`

5. **Verify**
   ```bash
   curl https://<YOUR_HF_USERNAME>-resume-fit-checker.hf.space/health
   # Expected: {"status":"ok"}

   curl https://<YOUR_HF_USERNAME>-resume-fit-checker.hf.space/version
   # Expected: {"model":"all-MiniLM-L6-v2","git_sha":"<short sha>"}
   ```

6. **Open the UI**
   - https://huggingface.co/spaces/<YOUR_HF_USERNAME>/resume-fit-checker
   - Direct app URL: https://<YOUR_HF_USERNAME>-resume-fit-checker.hf.space/ui

### Notes
- Spaces sleep after ~30 min idle. Cold start takes ~30s (model already in image).
- To keep it warm, use HF's "persistent storage" or an external ping service.
- The `PORT` env var is set automatically by HF Spaces to 7860. The Dockerfile already uses 7860.

---

## Fly.io (alternative — for a stable API endpoint)

Use this if you want a persistent container that doesn't sleep and supports a custom domain.

```bash
# Install flyctl
curl -L https://fly.io/install.sh | sh

# Authenticate
fly auth login

# Launch (first time)
fly launch --name resume-fit-checker --region ord --dockerfile Dockerfile

# Deploy updates
fly deploy

# Check health
curl https://resume-fit-checker.fly.dev/health
```

Free hobby plan gives 3 shared-CPU VMs. The container image is ~1.5 GB (CPU torch + model); ensure your Fly volume is sized accordingly.
