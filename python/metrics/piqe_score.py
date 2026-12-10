"""PIQE (Venkatanath et al., 2015) through pyiqa; lower is better.

Single image:  python piqe_score.py <image_path>   ->   score: <value>
"""

PYIQA_NAME = 'piqe'

if __name__ == '__main__':
    import sys
    from iqa_common import run_single_image
    run_single_image(PYIQA_NAME, sys.argv[1:])
