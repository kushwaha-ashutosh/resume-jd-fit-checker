"""Gradio Blocks UI mounted at /ui."""
from __future__ import annotations

import gradio as gr

from core.match import get_match_service
from core.skills import skill_diff


def _run_match(resume_text: str, jd_text: str) -> tuple[str, str, str, str]:
    resume_text = resume_text.strip()
    jd_text = jd_text.strip()

    errors: list[str] = []
    if len(resume_text) < 50:
        errors.append("Résumé must be at least 50 characters.")
    if len(jd_text) < 50:
        errors.append("Job description must be at least 50 characters.")
    if len(resume_text) > 20_000:
        errors.append("Résumé exceeds 20 000 character limit.")
    if len(jd_text) > 20_000:
        errors.append("Job description exceeds 20 000 character limit.")
    if errors:
        msg = "  \n".join(errors)
        return msg, "", "", ""

    svc = get_match_service()
    result = svc.score(resume_text, jd_text)
    diff = skill_diff(resume_text, jd_text)

    score_str = (
        f"**Similarity score: {result.similarity_score:.1f} / 100**  \n"
        f"*(semantic overlap — not a hire probability)*"
    )
    matched_str = ", ".join(diff.matched) if diff.matched else "*(none detected)*"
    missing_str = ", ".join(diff.missing) if diff.missing else "*(none — great match!)*"
    extra_str = ", ".join(diff.extra) if diff.extra else "*(none)*"
    return score_str, matched_str, missing_str, extra_str


def build_gradio_app() -> gr.Blocks:
    with gr.Blocks(title="Résumé / JD Fit Checker", theme=gr.themes.Soft()) as demo:
        gr.Markdown(
            "# Résumé / JD Fit Checker\n"
            "Paste a résumé and a job description. "
            "Get a **similarity score** and a **skill-gap diff** — which required skills are present and which are missing.\n\n"
            "> Decision support for a human reviewer. Never an automated screen."
        )
        with gr.Row():
            resume_box = gr.Textbox(
                label="Résumé (plain text)",
                placeholder="Paste the candidate's résumé here…",
                lines=18,
            )
            jd_box = gr.Textbox(
                label="Job Description (plain text)",
                placeholder="Paste the job description here…",
                lines=18,
            )
        run_btn = gr.Button("Analyse", variant="primary")

        score_out = gr.Markdown(label="Score")
        with gr.Row():
            matched_out = gr.Textbox(label="Matched skills (in JD & résumé)", lines=3, interactive=False)
            missing_out = gr.Textbox(label="Missing skills (in JD, absent from résumé)", lines=3, interactive=False)
            extra_out = gr.Textbox(label="Extra skills (in résumé, not required by JD)", lines=3, interactive=False)

        run_btn.click(
            fn=_run_match,
            inputs=[resume_box, jd_box],
            outputs=[score_out, matched_out, missing_out, extra_out],
        )

        gr.Examples(
            examples=[
                [
                    (
                        "Jane Smith | jane@example.com\n"
                        "Senior Software Engineer with 7 years of experience.\n"
                        "Skills: Python, FastAPI, PostgreSQL, Docker, Kubernetes, "
                        "AWS, React, TypeScript, Redis, CI/CD with GitHub Actions, "
                        "machine learning with scikit-learn and PyTorch, REST API design, "
                        "agile methodology, team leadership and mentoring junior engineers."
                    ),
                    (
                        "We are hiring a Senior Backend Engineer.\n"
                        "Required: Python, FastAPI or Django, PostgreSQL, Docker, Kubernetes, "
                        "AWS or GCP, Redis, REST API, microservices architecture, "
                        "GitHub Actions CI/CD, strong communication skills.\n"
                        "Nice to have: Terraform, Spark, Go."
                    ),
                ]
            ],
            inputs=[resume_box, jd_box],
        )

    return demo
