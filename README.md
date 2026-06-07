# Résumé / JD Fit Checker

> **One-liner:** An unsupervised similarity score plus a transparent skill-gap diff (matched vs missing skills), served via FastAPI + Gradio, containerized, deployed to Hugging Face Spaces. The accompanying notebook documents *why* a supervised fit-scoring model isn't learnable from public data — and ships the honest, useful tool instead. Decision support for a human, never an automated reject.

---

## What it does

Paste a plain-text résumé and a job description. Get back:

| Output | What it means |
|---|---|
| **Similarity score** (0–100) | Bi-encoder cosine similarity. Measures topical overlap, *not* hire probability. Labeled honestly. |
| **Matched skills** | Skills the JD requires that the résumé evidences. |
| **Missing skills** | Skills the JD requires that the résumé does *not* evidence. These are the actionable gaps. |
| **Extra skills** | Skills in the résumé not mentioned in the JD (context for the reviewer). |

The **skill diff is the headline**. The score is useful context but is intentionally not dressed up as a probability.

---

## Why this design

Standard ML résumé screeners — most famously Amazon's — fail because they learn to proxy demographic signals (word choice, school names, gap patterns) that correlate with historical hires, not with actual job performance. This tool avoids that trap by design:

1. **No learned ranking.** Cosine similarity over bi-encoder embeddings gives topical overlap. It doesn't rank people; it measures text distance.
2. **No automated decision.** The output is shown to a human who makes the call.
3. **Faithful explanation.** The skill diff is computed directly from text, not post-hoc from a black-box model. "Missing: Terraform, Redis" means exactly that.

The `notebooks/` directory documents *why* supervised fit-scoring isn't learnable from the Kaggle résumé corpus — the dataset has no real fit labels, only categories, and category proximity is circular (it encodes the same thing cosine measures). That's an honest negative result, not a cover for giving up.

---

## Architecture

```
Container (FastAPI + Gradio, single process, stateless)
  │
  ├── GET  /health          → { status: "ok" }
  ├── GET  /version         → { model, git_sha }
  ├── POST /match           → { similarity_score, matched_skills, missing_skills, extra_skills }
  ├── GET  /docs            → Swagger UI (auto-generated)
  └── GET  /ui              → Gradio Blocks interface
          │
          ├── MatchService  (bi-encoder singleton, loaded once at startup)
          └── SkillExtractor (curated dictionary + rapidfuzz synonym matching)
```

**No database. No model server. No queue.** The workload is a pure function at demo scale — adding infra would be theater, not maturity.

---

## Running locally

### Prerequisites

- Python 3.10+
- pip

### Install

```bash
git clone <repo-url>
cd resume-fit-checker
pip install torch --index-url https://download.pytorch.org/whl/cpu   # CPU-only wheel (~200 MB)
pip install -r requirements.txt
```

### Run

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

- **Gradio UI:** http://localhost:8000/ui
- **API docs:** http://localhost:8000/docs
- **Health:** http://localhost:8000/health

### Example API call

```bash
curl -X POST http://localhost:8000/match \
  -H "Content-Type: application/json" \
  -d '{
    "resume_text": "Senior Python engineer, 7 years. Skills: Python, FastAPI, Docker, Kubernetes, PostgreSQL, AWS, Redis, REST API, microservices, GitHub Actions, machine learning, agile, communication.",
    "jd_text": "Backend Engineer needed. Required: Python, FastAPI, Docker, Kubernetes, AWS, Redis, REST API, microservices, GitHub Actions, Terraform, communication skills."
  }'
```

**Response:**

```json
{
  "similarity_score": 91.3,
  "matched_skills": ["aws", "communication", "docker", "fastapi", "github actions", "kubernetes", "microservices", "python", "redis", "rest"],
  "missing_skills": ["terraform"],
  "extra_skills": ["agile", "machine learning", "postgresql"],
  "model_version": "all-MiniLM-L6-v2"
}
```

---

## Running tests

```bash
pytest -v
```

31 tests covering: skill extraction, synonym resolution, match scoring, API validation (happy path + edge cases).

---

## Running with Docker

```bash
docker build -t resume-fit-checker .
docker run -p 7860:7860 resume-fit-checker
```

Open http://localhost:7860/ui — model is pre-baked in the image, no download at runtime.

---

## Environment variables

| Variable | Default | Description |
|---|---|---|
| `EMBED_MODEL` | `sentence-transformers/all-MiniLM-L6-v2` | HuggingFace model ID. Swap for a larger model if quality matters more than speed. |
| `PORT` | `7860` | Port uvicorn listens on (set by platform). |

No secrets required. The model downloads from HuggingFace Hub on first run (or is baked into the Docker image).

---

## Deployment

**Primary:** [Hugging Face Spaces](https://huggingface.co/spaces) — free, native Gradio support, ML-native audience, zero cost. Ideal for a portfolio piece a recruiter can click.

**Alternative for a real API:** [Fly.io](https://fly.io) — persistent container, custom domain, $0 on hobby plan. Better choice if you want a stable API endpoint that isn't tied to the HF Spaces sleep timer.

See [DEPLOY.md](DEPLOY.md) for step-by-step instructions.

---

## Model card

| Property | Value |
|---|---|
| Model | `sentence-transformers/all-MiniLM-L6-v2` |
| Type | Bi-encoder (unsupervised) |
| Size | ~90 MB |
| Score | Cosine similarity, rescaled to 0–100 |
| Score meaning | Semantic text overlap — **not** a hire probability |
| Skill extraction | Curated dictionary (~300 skills) + rapidfuzz synonym matching |
| Weakest link | Skill dictionary: misses jargon, context, and implicit skills ("led a team" → leadership not always caught) |

---

## Limitations (honest)

1. **Plain text only.** PDF/DOCX parsing is deferred — résumés need to be pasted as text.
2. **Similarity ≠ fit.** The score rewards topical overlap. A résumé full of JD keywords scores high even if the candidate can't do the job.
3. **Dictionary brittleness.** Skills outside the curated list won't be detected. The synonym table helps but isn't exhaustive.
4. **No ranking.** One résumé vs one JD. Multi-résumé ranking (bi-encoder + FAISS) is the natural Phase 3.

---

## At real scale — what changes

| What grows | What you'd add |
|---|---|
| Real (résumé, JD, outcome) labels | Supervised cross-encoder fine-tuning replaces cosine |
| Thousands of résumés per JD | FAISS ANN retrieval + cross-encoder re-rank |
| Multiple users, audit trail | Auth, SQLite/Postgres logging, proper feedback store |
| GPU availability | Split model into its own service; add batching |
| Observability | OpenTelemetry + Prometheus; real traffic gives real metrics to observe |
| Compliance | Genuine fairness audit against demographic proxies — *only meaningful once the model is actually making decisions* |
