# verification-helper: PROBLEM https://onlinejudge.u-aizu.ac.jp/courses/library/7/DPL/3/DPL_3_A

from cplib.sequence.grid import grid_square_area
from cplib.tools.fastio import FastIO


H, W = FastIO.read_ints(2)
grid = [FastIO.read_ints(W) for _ in range(H)]

FastIO.writeln(f'{grid_square_area(grid)}')
