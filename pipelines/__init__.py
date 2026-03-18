"""
MLFlow Orchestrator Pipelines Module

This module contains two main pipelines:
1. Training Pipeline: Orchestrates the complete ML workflow (ingest → train → evaluate → register)
2. Inference Pipeline: Loads production model and makes predictions
"""

from .training_pipeline import run_training_pipeline
from .inference_pipeline import run_inference

__all__ = [
    "run_training_pipeline",
    "run_inference",
]
