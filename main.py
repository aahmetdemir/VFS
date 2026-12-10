"""Example: run the VFS pipeline for one real and one fake video (Python only).

Extracts face crops, computes NR-IQA metrics (BRISQUE + deep IQA models) and
writes per-frame metric CSVs plus a VFS summary.

    python main.py                                   # example pair in example_videos/
    python main.py --real path/to/real.mp4 --fake path/to/fake.mp4 --out results
    python main.py --metrics BRISQUE MANIQA

Output files:
    <out>/
      ├── real_crops/       face crops from the real video
      ├── fake_crops/       face crops from the fake video
      ├── real_iqm.csv      per-frame metric scores (real)
      ├── fake_iqm.csv      per-frame metric scores (fake)
      └── vfs_summary.csv   VFS for each metric
"""

import argparse
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, 'python'))

from pair_run import pair_run  # noqa: E402  (needs the python/ folder on sys.path)

# 1. Input videos (example pair from FaceForensics++)
REAL_VIDEO = os.path.join(ROOT, 'example_videos', 'real', '125.mp4')
FAKE_VIDEO = os.path.join(ROOT, 'example_videos', 'fake', '125_038.mp4')

# 2. Output directory
OUT_DIR = os.path.join(ROOT, 'results')

# 3. Metrics
METRICS = ['BRISQUE', 'LIQE', 'MANIQA', 'MUSIQ', 'DBCNN', 'TRES']


def main():
    parser = argparse.ArgumentParser(description='VFS for one real/fake video pair.')
    parser.add_argument('--real', default=REAL_VIDEO, help='real (pristine) video')
    parser.add_argument('--fake', default=FAKE_VIDEO, help='fake (manipulated) video')
    parser.add_argument('--out', default=OUT_DIR, help='output folder')
    parser.add_argument('--metrics', nargs='+', default=METRICS, help='NR-IQA metrics')
    args = parser.parse_args()

    vfs = pair_run(args.real, args.fake, args.out, args.metrics)
    for metric, value in vfs.items():
        print('  %-8s VFS = %.4f' % (metric, value))


if __name__ == '__main__':
    main()
