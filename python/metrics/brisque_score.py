"""BRISQUE (Mittal, Moorthy & Bovik, 2012) through pyiqa; lower is better.

'brisque_matlab' uses the BRISQUE model of MATLAB's brisque function.

Single image:  python brisque_score.py <image_path>   ->   score: <value>
"""

PYIQA_NAME = 'brisque_matlab'

if __name__ == '__main__':
    import sys
    from iqa_common import run_single_image
    run_single_image(PYIQA_NAME, sys.argv[1:])
