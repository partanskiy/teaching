#!/usr/bin/env python3
"""Build vector illustrations and check the constructions used in the solutions."""
from fractions import Fraction
from itertools import combinations
from math import sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIGURES = ROOT / 'figures'


def svg(width, height, elements):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
            f'height="{height}" viewBox="0 0 {width} {height}">'
            + ''.join(elements) + '</svg>\n')


def honeycomb():
    selected = [(0, 0), (0, 2), (0, 3), (2, 1),
                (3, 0), (1, 0), (1, 1), (1, 3)]
    assert len(set(selected)) == 8
    assert all((m - n) % 3 in [0, 1] for m, n in selected)
    for a, b in combinations(selected, 2):
        m, n = [(Fraction(x) + y) / 2 for x, y in zip(a, b)]
        assert m.denominator != 1 or n.denominator != 1 or (m - n) % 3 == 2

    def point(m, n):
        return 65 + 44 * (m + n / 2), 195 - 44 * sqrt(3) * n / 2

    vertices = [(m, n) for m in range(-1, 6) for n in range(-1, 5)
                if (m - n) % 3 in [0, 1]]
    edges = []
    for a, b in combinations(vertices, 2):
        dm, dn = a[0] - b[0], a[1] - b[1]
        if dm * dm + dm * dn + dn * dn == 1:
            x1, y1 = point(*a)
            x2, y2 = point(*b)
            edges.append(f'<path d="M{x1},{y1} L{x2},{y2}" stroke="#aaa" fill="none"/>')
    for m, n in vertices:
        x, y = point(m, n)
        if (m, n) in selected:
            edges.append(f'<circle cx="{x}" cy="{y}" r="5" fill="#111"/>')
            edges.append(f'<text x="{x + 7}" y="{y - 7}" font-family="serif" '
                         f'font-size="12">({m},{n})</text>')
        else:
            edges.append(f'<circle cx="{x}" cy="{y}" r="2" fill="#aaa"/>')
    (FIGURES / 'honeycomb.svg').write_text(svg(340, 250, edges))


def table():
    for n in [1, 2, 4, 10, 50]:
        board = [[int(i % 2 == 0) if j <= i else int((i + j) % 2 == 0)
                  for j in range(1, 2 * n + 1)] for i in range(1, 2 * n + 1)]
        rows = [sum(row) for row in board]
        assert len(set(rows)) == 2 * n
        assert all(sum(row[j] for row in board) == n for j in range(2 * n))
        h = sum(row[j] != row[j + 1] for row in board for j in range(2 * n - 1))
        v = sum(board[i][j] != board[i + 1][j]
                for i in range(2 * n - 1) for j in range(2 * n))
        assert h == 2 * n * (n - 1)
        assert v == 4 * n * n - 3 * n + 1
        assert h + v == 6 * n * n - 5 * n + 1
        if n != 4:
            continue
        elements = []
        for i, row in enumerate(board):
            for j, black in enumerate(row):
                elements.append(f'<rect x="{20 + 20 * j}" y="{10 + 20 * i}" '
                                f'width="20" height="20" fill="{"#222" if black else "white"}" '
                                'stroke="#888" stroke-width="0.6"/>')
            elements.append(f'<text x="190" y="{24 + 20 * i}" font-family="serif" '
                            f'font-size="13">{sum(row)}</text>')
        (FIGURES / 'table.svg').write_text(svg(220, 180, elements))


def relay():
    a = b = Fraction(0)
    va, vb = 2, 1
    previous = 0
    switches = [0, 0]
    for j in range(1, 39):
        time = 2 * j - 1
        a += va * (time - previous)
        b += vb * (time - previous)
        assert a - b == (-1) ** (j + 1)
        if j % 2:
            vb = j + 2
            switches[1] += 1
        else:
            va = j + 2
            switches[0] += 1
        assert a + va - b - vb == 0
        previous = time
    a += va * (77 - previous)
    b += vb * (77 - previous)
    assert switches == [19, 19] and a == 1598 and b == 1597


def main():
    FIGURES.mkdir(exist_ok=True)
    honeycomb()
    table()
    relay()
    print('Verified honeycomb midpoints, table constructions and all 38 relay crossings.')


if __name__ == '__main__':
    main()
