# /// script
# requires-python = ">=3.10"
# ///
from typing import Generator, TypeAlias

Cell: TypeAlias = tuple[int, int]
Grid: TypeAlias = dict[Cell, int | None]
Stack: TypeAlias = list[Cell]
_vals = frozenset(range(1,10))

def make_stack(grid: Grid) -> Stack:
    return [(y, x)
            for y in range(8,-1,-1)
            for x in range(8,-1,-1)
            if grid[(y, x)] is None]

def grid_range(y: int, x: int) -> Generator[Cell, None, None]:
    for gy in range((gy0 := 3 * (y // 3)), gy0 + 3):
        for gx in range((gx0 := 3 * (x // 3)), gx0 + 3):
            yield (gy, gx)

def solve(grid: Grid, stack: Stack) -> bool:
    if not stack:
        return True
    y, x = stack.pop()
    possible = _vals - (
        set(grid[(y, j)] for j in range(9))
        .union(set(grid[(i, x)] for i in range(9)))
        .union(set(grid[z] for z in grid_range(y, x))))
    for p in possible:
        grid[(y, x)] = p
        if solve(grid, stack):
            return True
    grid[(y, x)] = None
    stack.append((y, x))
    return False

def print_grid(grid: Grid):
    for y in range(9):
        for x in range(9):
            print(grid[(y, x)] if grid[(y, x)] is not None else '?',
                  end='  ' if (x + 1) % 3 == 0 else ' ')
        print('\n' if (y + 1) % 3 == 0 else '')

def create_grid() -> Grid:
    grid: Grid = dict()
    for y in range(9):
        for x in range(9):
            i = input(f"row {y + 1}, col {x + 1}: ")
            grid[(y,x)] = (None if not i else int(i))
    return grid

def test():
    # Evil Puzzle 690,381,124 - https://www.websudoku.com/?level=4&set_id=690381124
    grid = {
        (0, 0): None, (0, 1):    6, (0, 2): None, (0, 3):    8, (0, 4):    2, (0, 5): None, (0, 6): None, (0, 7): None, (0, 8): None,
        (1, 0): None, (1, 1): None, (1, 2):    4, (1, 3): None, (1, 4): None, (1, 5): None, (1, 6):    8, (1, 7): None, (1, 8): None,
        (2, 0):    8, (2, 1): None, (2, 2): None, (2, 3): None, (2, 4): None, (2, 5):    1, (2, 6): None, (2, 7):    3, (2, 8): None,
        (3, 0): None, (3, 1):    1, (3, 2):    5, (3, 3): None, (3, 4): None, (3, 5): None, (3, 6): None, (3, 7): None, (3, 8):    6,
        (4, 0): None, (4, 1):    7, (4, 2): None, (4, 3): None, (4, 4):    6, (4, 5): None, (4, 6): None, (4, 7):    2, (4, 8): None,
        (5, 0):    6, (5, 1): None, (5, 2): None, (5, 3): None, (5, 4): None, (5, 5): None, (5, 6):    3, (5, 7):    1, (5, 8): None,
        (6, 0): None, (6, 1):    4, (6, 2): None, (6, 3):    9, (6, 4): None, (6, 5): None, (6, 6): None, (6, 7): None, (6, 8):    3,
        (7, 0): None, (7, 1): None, (7, 2):    7, (7, 3): None, (7, 4): None, (7, 5): None, (7, 6):    4, (7, 7): None, (7, 8): None,
        (8, 0): None, (8, 1): None, (8, 2): None, (8, 3): None, (8, 4):    3, (8, 5):    8, (8, 6): None, (8, 7):    9, (8, 8): None
    }
    from time import perf_counter
    start = perf_counter()
    solved = solve(grid, make_stack(grid))
    stop = perf_counter()
    print_grid(grid)
    if solved:
        print(f"Solved in {stop - start:.03f} s")
    else:
        print(f"No solution computed in {stop - start:.03f} s")

def main():
    grid = create_grid()
    stack = make_stack(grid)
    from time import perf_counter
    start = perf_counter()
    solved = solve(grid, stack)
    stop = perf_counter()
    print_grid(grid)
    if solved:
        print(f"Solved in {stop - start:.03f} s")
    else:
        print(f"No solution computed in {stop - start:.03f} s")

if __name__ == "__main__":
    main()
