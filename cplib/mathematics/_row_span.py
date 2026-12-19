"""Incremental coordinates over a prime field."""


class RowSpan:
    # Keep the coefficients of each pivot in the original (possibly
    # dependent) rows. Polynomial shifts often introduce dependencies.
    def __init__(self, mod: int) -> None:
        self.mod = mod
        self.pivots: list[tuple[int, list[int], list[int]]] = []
        self.size = 0

    def reduce(self, row: list[int]) -> tuple[list[int], list[int]]:
        coords = [0] * self.size
        for j, pivot, weights in self.pivots:
            x = row[j]
            if x:
                row = [(a - x*b) % self.mod for a, b in zip(row, pivot)]
                for i, y in enumerate(weights):
                    coords[i] = (coords[i] + x*y) % self.mod
        return row, coords

    def add(self, row: list[int]) -> None:
        row, coords = self.reduce(row)
        self.size += 1
        for j, x in enumerate(row):
            if x:
                inv = pow(x, -1, self.mod)
                self.pivots.append((j, [v*inv % self.mod for v in row],
                                    [(-v*inv) % self.mod for v in coords] + [inv]))
                break

    def solve(self, row: list[int]) -> list[int] | None:
        residual, coords = self.reduce(row)
        return None if any(residual) else coords
