"""NIQE (Mittal, Soundararajan & Bovik, 2013) through pyiqa; lower is better.

'niqe_matlab' uses the NIQE model parameters of MATLAB's niqe function.

Single image:  python niqe_score.py <image_path>   ->   score: <value>
"""

PYIQA_NAME = 'niqe_matlab'

if __name__ == '__main__':
    import sys
    from iqa_common import run_single_image
    run_single_image(PYIQA_NAME, sys.argv[1:])
