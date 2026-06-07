"""Entry point: FastAPI app + Gradio mounted at /ui."""
from __future__ import annotations

import logging
import sys

import gradio as gr
from fastapi import FastAPI
from fastapi.responses import JSONResponse, RedirectResponse

from api.router import router
from ui.app import build_gradio_app

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
    stream=sys.stdout,
)

app = FastAPI(
    title="Résumé / JD Fit Checker",
    description=(
        "Unsupervised similarity score + skill-gap diff between a résumé and a job description. "
        "Decision support for a human — never an automated reject."
    ),
    version="1.0.0",
)

app.include_router(router)

# Mount Gradio UI at /ui
gradio_blocks = build_gradio_app()
app = gr.mount_gradio_app(app, gradio_blocks, path="/ui")


@app.get("/", include_in_schema=False)
async def root():
    """Redirect root to the Gradio UI."""
    return RedirectResponse(url="/ui")
