"""Shared helpers for the NR-IQA metrics (pyiqa)."""

import sys

import pyiqa
import torch

_MODELS = {}


def get_device():
    """CUDA if available, otherwise CPU."""
    return torch.device('cuda') if torch.cuda.is_available() else torch.device('cpu')


def load_model(pyiqa_name, device=None):
    """pyiqa model pyiqa_name, created once per process and device."""
    if device is None:
        device = get_device()
    key = (pyiqa_name, str(device))
    if key not in _MODELS:
        _MODELS[key] = pyiqa.create_metric(pyiqa_name, device=device)
    return _MODELS[key]


def score_image(model, image_path):
    """Score of one image file; pyiqa reads the file as an RGB image."""
    return float(model(image_path).item())


def run_single_image(pyiqa_name, args):
    """Command-line use: prints 'score: <value>' for one image."""
    if len(args) != 1:
        print('usage: python <metric>_score.py <image_path>', file=sys.stderr)
        sys.exit(2)
    print('score:', score_image(load_model(pyiqa_name), args[0]))
