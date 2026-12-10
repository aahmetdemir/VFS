"""Per-image NR-IQA scores of every face crop in a folder.

Writes one CSV with the header  Frame,<METRIC1>,<METRIC2>,...  and one row per
image (*.png, *.jpg, *.jpeg), in natural order of the file names
(cropped_frame_0, cropped_frame_1, ..., cropped_frame_19). A score that cannot
be computed is left as an empty cell.

The pyiqa model of a metric is named by PYIQA_NAME in metrics/<metric>_score.py
(for example metrics/maniqa_score.py for 'MANIQA').
"""

import csv
import glob
import importlib
import math
import os
import re
import sys

from metrics.iqa_common import get_device, load_model, score_image

IMAGE_PATTERNS = ('*.png', '*.jpg', '*.jpeg')


def natural_key(name):
    """Sort key that puts 'frame_2' before 'frame_10'."""
    return [int(part) if part.isdigit() else part.lower()
            for part in re.split(r'(\d+)', name)]


def list_images(img_dir):
    """Image files in img_dir, in natural order of their names."""
    paths = set()
    for pattern in IMAGE_PATTERNS:
        paths.update(glob.glob(os.path.join(glob.escape(img_dir), pattern)))
    return sorted(paths, key=lambda p: natural_key(os.path.basename(p)))


def load_metric_models(metrics, device=None):
    """{metric: pyiqa model}; a metric without a metrics/<metric>_score.py maps to None."""
    if device is None:
        device = get_device()
    models = {}
    for name in metrics:
        try:
            module = importlib.import_module('metrics.%s_score' % name.lower())
        except ModuleNotFoundError:
            print('[WARN] metrics/%s_score.py not found; %s is left empty.'
                  % (name.lower(), name), file=sys.stderr)
            models[name] = None
            continue
        models[name] = load_model(module.PYIQA_NAME, device)
    return models


def compute_metrics_for_folder(img_dir, out_csv, metrics, models=None, device=None):
    """Scores every image in img_dir with every metric and writes out_csv."""
    if not os.path.isdir(img_dir):
        raise FileNotFoundError('Image folder not found: %s' % img_dir)
    if models is None:
        models = load_metric_models(metrics, device)

    images = list_images(img_dir)
    if not images:
        print('[WARN] no images found in %s' % img_dir, file=sys.stderr)

    with open(out_csv, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['Frame'] + list(metrics))
        for path in images:
            row = [os.path.basename(path)]
            for name in metrics:
                score = float('nan')
                if models.get(name) is not None:
                    try:
                        score = score_image(models[name], path)
                    except Exception as err:  # the cell stays empty, the run goes on
                        print('[WARN] %s failed on %s: %s'
                              % (name, os.path.basename(path), err), file=sys.stderr)
                row.append('' if math.isnan(score) else '%.6f' % score)
            writer.writerow(row)
