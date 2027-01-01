#!/usr/bin/env python3
"""Read every punched hole of the PI-M film tape scan into a 22-column bit matrix.

usage: decode.py scan.png out.txt
Holes are found twice: as bright components of the right size, and by sampling
the brightness of every grid cell. Any disagreement is an error.
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

Image.MAX_IMAGE_PIXELS = None
COLS, PITCH = 22, 18.625            # columns, row pitch in pixels (3 per sprocket hole)
SEAMS = [1580, 4570, 7785, 10680, 13765, 16745, 19930, 26080]  # approximate stitch lines


def components(gray):
    lab, _ = ndimage.label(gray > 150)
    area = np.bincount(lab.ravel())
    out = []
    for i, (sy, sx) in enumerate(ndimage.find_objects(lab), 1):
        out.append(((sy.start + sy.stop) / 2, (sx.start + sx.stop) / 2,
                    sy.stop - sy.start, sx.stop - sx.start, area[i]))
    return np.array(out)


def main(path, out):
    gray = np.asarray(Image.open(path).convert('L'))
    c = components(gray)
    h, w, a = c[:, 2], c[:, 3], c[:, 4]
    spr = c[(a > 550) & (h > 18) & (h < 26) & (w > 27) & (w < 36)]
    left, right = (s[s[:, 0].argsort()] for s in (spr[spr[:, 1] < 500], spr[spr[:, 1] > 500]))
    lx = lambda y: np.interp(y, left[:, 0], left[:, 1])
    rx = lambda y: np.interp(y, right[:, 0], right[:, 1])
    # Everything above the first stitch is the handwritten leader: no data holes.
    skipped = c[:, 0] <= SEAMS[0] + 20
    small = c[~skipped & (a > 60) & (a < 230) & (h > 5) & (h < 16) & (w > 10) & (w < 20)]
    u = (small[:, 1] - lx(small[:, 0])) / (rx(small[:, 0]) - lx(small[:, 0]))
    index = small[abs(u) < .03][:, 0]
    holes = small[(u > .05) & (u < .95)]
    u = u[(u > .05) & (u < .95)]
    # Sprocket numbers: a stitch moves a hole by less than half a pitch.
    num = np.concatenate([[0], np.cumsum(np.round(np.diff(left[:, 0]) / 56).astype(int))])
    # Columns from a line fit to the holes themselves.
    c0, dc = .0957, .0393
    for _ in range(5):
        k = np.round((u - c0) / dc)
        dc, c0 = np.polyfit(k, u, 1)
    k = np.round((u - c0) / dc).astype(int)
    print('column fit %.4f + %.5f k, worst residual %.2f' % (c0, dc, abs((u - c0) / dc - k).max()))
    assert k.min() == 0 and k.max() == COLS - 1

    # Each stitched section has its own skew and row phase.
    bounds = [0] + SEAMS + [gray.shape[0]]
    fits = []
    for lo, hi in zip(bounds, bounds[1:]):
        m = (holes[:, 0] > lo + 40) & (holes[:, 0] < hi - 40)
        if m.sum() < 30:
            fits.append(None)
            continue
        y, x = holes[m, 0], holes[m, 1]
        score = lambda s: np.exp(2j * np.pi * (y - s * x) / PITCH).mean()
        s = max(np.arange(-.02, .02, .0002), key=lambda s: abs(score(s)))
        phase = np.angle(score(s)) / 2 / np.pi
        q = (left[:, 0] > lo + 40) & (left[:, 0] < hi - 40)
        f = (left[q, 0] - s * left[q, 1]) / PITCH - phase
        off = f - 3 * num[q]                     # row number minus 3 x sprocket number
        fits.append((s, phase, np.median(off)))
        print('section %5d-%5d skew %+.4f offset %.2f spread %.2f' % (lo, hi, s, np.median(off), np.ptp(off)))
    frac = np.median([(f[2] + .5) % 1 - .5 for f in fits if f])
    rows, resid = [], []
    for (y, x) in holes[:, :2]:
        s, phase, off = fits[np.searchsorted(SEAMS, y)]
        v = (y - s * x) / PITCH - phase
        best = (abs(v - round(v)), int(round(v - (off - frac))))
        resid.append(best[0]); rows.append(best[1])
    rows = np.array(rows)
    print('holes %d, worst row residual %.2f' % (len(rows), max(resid)))
    n = rows.max() - rows.min() + 1
    base = rows.min()
    marks = []
    for y in sorted(index):
        fit = fits[np.searchsorted(SEAMS, y)]
        if fit is not None:
            s, phase, off = fit
            marks.append((y - s * lx(y)) / PITCH - phase - (off - frac) - base)
    # Measure edge marks independently of any proposed instruction boundaries.
    nearest = np.rint(marks).astype(int)
    assert len(index) == len(marks) and np.array_equal(nearest, np.arange(-11, 1460, 15))
    print('99 index marks, nearest rows -11..1459 step 15, max offset %.3f rows'
          % max(abs(marks - nearest)))
    grid = np.zeros((n, COLS), int)
    np.add.at(grid, (rows - base, k), 1)
    print('cells hit twice: %d' % (grid > 1).sum())

    # Independent reading: brightness at the predicted centre of every cell.
    ypos = {}
    for r, kk, (y, x) in zip(rows, k, holes[:, :2]):
        j = min(np.searchsorted(SEAMS, y), len(fits) - 1)
        s = fits[j][0] if fits[j] else 0
        ypos.setdefault(r - base, []).append((y - s * x, s))
    bright = np.zeros((n, COLS))
    for r, v in ypos.items():
        y0, s = np.median(v, axis=0)
        xl, xr = lx(y0), rx(y0)
        for q in range(COLS):
            x = xl + (c0 + dc * q) * (xr - xl)
            y = y0 + s * x
            bright[r, q] = gray[int(y) - 2:int(y) + 3, int(x) - 2:int(x) + 3].mean()
    on, offv = bright[grid > 0], bright[(grid == 0) & (grid.sum(1) > 0)[:, None]]
    print('brightness: darkest hole %.0f, brightest blank cell %.0f' % (on.min(), offv.max()))
    bad = np.argwhere((bright > 150) != (grid > 0))
    print('disagreements: %d %s' % (len(bad), [(int(r), int(q), int(bright[r, q])) for r, q in bad]))
    print('index hole spacing (px): %s' % dict(zip(*np.unique(np.round(np.diff(np.sort(index))), return_counts=True))))
    with open(out, 'w') as f:
        for r in range(n):
            f.write('%04d %s\n' % (r, ''.join('.1'[int(g > 0)] for g in grid[r])))
    print('rows %d, punched %d' % (n, (grid.sum(1) > 0).sum()))


if __name__ == '__main__':
    main(*sys.argv[1:])
