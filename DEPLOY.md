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

3. **Push the code**
   ```bash
   # Add HF Spaces as a remote
   git remote add space https://huggingface.co/spaces/<YOUR_HF_USERNAME>/resume-fit-checker

   # Push
   git push space main
   ```
   HF Spaces detects the Dockerfile and builds automatically. Build takes ~5–10 minutes (pip install + model download).

4. **Verify**
   ```bash
   curl https://<YOUR_HF_USERNAME>-resume-fit-checker.hf.space/health
   # Expected: {"status":"ok"}
   ```

5. **Open the UI**
   - https://huggingface.co/spaces/<YOUR_HF_USERNAME>/resume-fit-checker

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
