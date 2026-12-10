"""End-to-end VFS pipeline for a single REAL & FAKE video pair.

  1) Face extraction with dlib            -> real_crops/, fake_crops/
  2) NR-IQA metrics for every face crop   -> real_iqm.csv, fake_iqm.csv
  3) VFS (Cohen's d) for every metric     -> vfs_summary.csv
"""

import os

from compute_metrics_for_folder import compute_metrics_for_folder, load_metric_models
from compute_vfs_between_csvs import compute_vfs_between_csvs
from pair_extract_faces import NUM_FRAMES, PADDING, extract_pair

DEFAULT_METRICS = ['BRISQUE', 'NIQE', 'PIQE']   # minimal default, no deep models


def pair_run(real_video, fake_video, out_dir=None, metrics=None,
             n_frames=NUM_FRAMES, padding=PADDING, device=None):
    """Runs the three steps for one pair and returns {metric: VFS}."""
    if not out_dir:
        out_dir = os.path.join(os.getcwd(), 'OUT_pair')
    os.makedirs(out_dir, exist_ok=True)
    if not metrics:
        metrics = DEFAULT_METRICS

    # Step 1) Face extraction
    real_crop_dir, fake_crop_dir = extract_pair(real_video, fake_video, out_dir,
                                                n_frames, padding)

    # Step 2) Metric computation; each model is loaded once and used for both videos
    models = load_metric_models(metrics, device)
    real_csv = os.path.join(out_dir, 'real_iqm.csv')
    fake_csv = os.path.join(out_dir, 'fake_iqm.csv')
    compute_metrics_for_folder(real_crop_dir, real_csv, metrics, models)
    compute_metrics_for_folder(fake_crop_dir, fake_csv, metrics, models)

    # Step 3) VFS summary
    summary_csv = os.path.join(out_dir, 'vfs_summary.csv')
    vfs = compute_vfs_between_csvs(real_csv, fake_csv, summary_csv)

    print('Done.\nOutputs:\n  %s\n  %s\n  %s' % (real_csv, fake_csv, summary_csv))
    return vfs
