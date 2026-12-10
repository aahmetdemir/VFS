"""VFS between a real and a fake video from their per-frame metric CSVs.

For every metric column (all columns except 'Frame'), VFS is Cohen's d between
the real and the fake scores, as in Eq. (1) and (2) of the paper:

    VFS      = |mean_real - mean_fake| / s_pooled
    s_pooled = sqrt(((n_real - 1) * s_real^2 + (n_fake - 1) * s_fake^2)
                    / (n_real + n_fake - 2))

s is the sample standard deviation (N - 1). Empty cells are ignored.
Output columns: Metric,VFS,Mean_real,Mean_fake,N_real,N_fake
"""

import csv
import math

import numpy as np


def _to_float(text):
    try:
        return float(text)
    except ValueError:
        return float('nan')


def read_metric_csv(path):
    """(metric names, {column: float array}) of a CSV from compute_metrics_for_folder."""
    with open(path, newline='', encoding='utf-8') as f:
        rows = list(csv.reader(f))
    if not rows:
        return [], {}
    header, body = rows[0], rows[1:]
    columns = {name: np.array([_to_float(row[j]) if j < len(row) else float('nan')
                               for row in body], dtype=float)
               for j, name in enumerate(header)}
    metrics = header[1:] if header[0].lower() == 'frame' else header
    return metrics, columns


def cohens_d(x, y):
    """|mean(x) - mean(y)| / s_pooled for two 1-D arrays without NaNs."""
    nx, ny = x.size, y.size
    dof = nx + ny - 2
    if dof <= 0:
        return float('nan')
    var_x = x.var(ddof=1) if nx > 1 else 0.0
    var_y = y.var(ddof=1) if ny > 1 else 0.0
    pooled = math.sqrt(((nx - 1) * var_x + (ny - 1) * var_y) / dof)
    diff = abs(float(x.mean()) - float(y.mean()))
    if pooled == 0:
        return float('nan') if diff == 0 else float('inf')
    return diff / pooled


def _fmt(value):
    if math.isnan(value):
        return 'NaN'
    if math.isinf(value):
        return 'Inf'
    return '%.6f' % value


def compute_vfs_between_csvs(real_csv, fake_csv, out_csv):
    """Writes the VFS of every metric to out_csv and returns {metric: VFS}."""
    metrics, real = read_metric_csv(real_csv)
    _, fake = read_metric_csv(fake_csv)

    results = {}
    with open(out_csv, 'w', newline='', encoding='utf-8') as f:
        f.write('Metric,VFS,Mean_real,Mean_fake,N_real,N_fake\n')
        for m in metrics:
            if m not in fake:
                f.write('%s,NaN,NaN,NaN,NaN,NaN\n' % m)
                results[m] = float('nan')
                continue

            x = real[m][~np.isnan(real[m])]
            y = fake[m][~np.isnan(fake[m])]
            if x.size == 0 or y.size == 0:
                f.write('%s,NaN,NaN,NaN,%d,%d\n' % (m, x.size, y.size))
                results[m] = float('nan')
                continue

            vfs = cohens_d(x, y)
            f.write('%s,%s,%s,%s,%d,%d\n' % (m, _fmt(vfs), _fmt(float(x.mean())),
                                            _fmt(float(y.mean())), x.size, y.size))
            results[m] = vfs
    return results
