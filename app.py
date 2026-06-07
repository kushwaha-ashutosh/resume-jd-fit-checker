# HF Spaces entry point — thin shim that calls main.py
# HF Spaces with Docker SDK looks for a running server on port 7860;
# this file is only needed if using the "Gradio" SDK mode.
# With Docker SDK (our choice) the Dockerfile CMD handles startup.
# This file is kept as a placeholder so the repo is compatible with
# both Docker-SDK and Gradio-SDK Spaces if someone switches the config.
from main import app  # noqa: F401
