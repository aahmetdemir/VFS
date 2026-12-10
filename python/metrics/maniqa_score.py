"""MANIQA (Yang et al., 2022) through pyiqa; higher is better.

Single image:  python maniqa_score.py <image_path>   ->   score: <value>
"""

PYIQA_NAME = 'maniqa'

if __name__ == '__main__':
    import sys
    from iqa_common import run_single_image
    run_single_image(PYIQA_NAME, sys.argv[1:])
