from typing import TypeAlias, Literal, Iterator

import itertools as it
import operator
from functools import reduce
from time import perf_counter

from selenium import webdriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as ec

Coord: TypeAlias = tuple[int, int]
Cell: TypeAlias = set[str]
Grid: TypeAlias = dict[Coord, Cell]

empty = set()
_all_set = set(map(str, range(1, 10)))



def just_one(s: set[str], default: str = " ") -> str:
    return default if len(s) != 1 else next(iter(s))


def print_grid(grid: Grid):
    row = "-" * 37 + "\n"
    big_row = "=" * 37 + "\n"
    s = "\n    0   1   2   3   4   5   6   7   8\n  "
    for k in it.product(range(9), range(9)):
        if k[1] == 0:
            if k[0] != 0:
                s += "‖\n  "
            s += (big_row if k[0] % 3 == 0 else row) + f"{k[0]} "
        s += f"{'‖' if k[1] % 3 == 0 else '|'} {just_one(grid[k])} "
    s += "‖\n  "
    s += big_row
    print(s)


def subgrid_iter(c: Coord) -> Iterator[tuple[int, int]]:
    i = 3 * (c[0] // 3)
    j = 3 * (c[1] // 3)
    for k in it.product(range(i, i + 3), range(j, j + 3)):
        yield k


def subgrid_index(c: Coord) -> int:
    return 3 * (c[0] // 3) + (c[1] // 3)


def initialize(grid: Grid) -> tuple[list[Coord], set[Coord]]:
    row_set: list[set[str]] = [
        reduce(operator.or_, (grid[(i, j)] for j in range(9)), set()) for i in range(9)
    ]
    col_set: list[set[str]] = [
        reduce(operator.or_, (grid[(i, j)] for i in range(9)), set()) for j in range(9)
    ]
    box_set: list[set[str]] = [
        reduce(operator.or_, (grid[c] for c in subgrid_iter(k)), set())
        for k in it.product((0, 3, 6), (0, 3, 6))
    ]
    queue: list[Coord] = []
    unsolved: set[Coord] = set()
    for c in it.product(range(9), range(9)):
        if grid[c]:
            continue
        unsolved.add(c)
        v = _all_set.difference(
            row_set[c[0]].union(col_set[c[1]]).union(box_set[subgrid_index(c)])
        )
        if len(v) == 1:
            queue.insert(0, c)
        else:
            queue.append(c)
        grid[c] = v
    return queue, unsolved


def scan(c: Coord, which: Literal["r", "c", "g"]) -> Iterator[tuple[int, int]]:
    if which == "r":
        return zip(it.repeat(c[0], 9), range(9))
    elif which == "c":
        return zip(range(9), it.repeat(c[1], 9))
    else:
        return subgrid_iter(c)


def update_grid(
    grid: Grid,
    keep: list[Coord],
    values: Cell,
    which: Literal["r", "c", "g"],
    queue: list[Coord],
    unsolved: set[Coord],
    debug: bool = False,
):
    for c in scan(keep[0], which):
        if c in keep or c not in unsolved or not grid[c] & values:
            continue
        v = grid[c].difference(values)
        if len(v) == 1:
            if debug:
                print(
                    f"    {_debug_which(which)} cell {c} -> {v}, move to front of queue since only one value"
                )
            try:
                queue.remove(c)
            except ValueError:
                pass
            queue.insert(0, c)
        else:
            if debug:
                print(
                    f"    {_debug_which(which)} cell {c} -> {v}, append to queue since more than one value"
                )
            if c not in queue:
                queue.append(c)
        grid[c] = v


def find_unique_subgroup(
    grid: Grid,
    c: Coord,
    queue: list[Coord],
    unsolved: set[Coord],
    debug: bool = False
):
    v = grid[c]
    ln = len(v)
    for w in ('r','c','g'):
        n = 1
        subgroup: list[Coord] = [c]
        for k in scan(c, w):
            if c == k:
                continue
            if k in unsolved:
                n += 1
                if v.issuperset(grid[k]):
                    subgroup.append(k)
        if len(subgroup) == ln:
            if debug:
                bonus = "" if ln < n else f" but it doesn't matter (only {n} {_debug_which(w)} cells)"
                print(f"  {v} is a superset of {ln} {_debug_which(w)} cells {subgroup}{bonus}")
            if ln < n:
                update_grid(grid, subgroup, v, w, queue, unsolved, debug)
        elif debug:
            print(f"  {v} is not a superset of {ln} {_debug_which(w)} cells")


def find_unique(
    grid: Grid,
    c: Coord,
    queue: list[Coord],
    unsolved: set[Coord],
    debug: bool = False
) -> bool:
    if len(grid[c]) == 1:
        if debug:
            print(f"  {c} -> {grid[c]} (only possible value)")
        v = [c]
        for w in ('r','c','g'):
            update_grid(grid, v, grid[c], w, queue, unsolved, debug)
        unsolved.remove(c)
        if debug:
            print_grid(grid)
        return True
    for which in ('r','c','g'):
        val = grid[c]
        for k in scan(c, which):
            if k == c or k not in unsolved:
                continue
            val = val.difference(grid[k])
            if not val:
                break
        if len(val) == 1:
            if debug:
                print(f"  {val} is unique to {c} by {_debug_which(which)} cells")
            grid[c] = val
            coords = [c]
            for w in ('r','c','g'):
                if w == which:
                    continue
                update_grid(grid, coords, val, w, queue, unsolved, debug)
            unsolved.remove(c)
            if debug:
                print_grid(grid)
            return True
    if debug:
        print(f"  {grid[c]} are not unique to {c} by row, column, or subgrid cells")
    return False


def _debug_which(which: Literal["r", "c", "g"]) -> str:
    if which == "r":
        return "row"
    elif which == "c":
        return "column"
    else:
        return "subgrid"


_chunks = (
    ((0,1,2), (3,4,5,6,7,8)),
    ((3,4,5), (0,1,2,6,7,8)),
    ((6,7,8), (0,1,2,3,4,5))
)

def get_chunks(n: int, which: Literal['r','c']) -> Iterator[tuple[tuple[tuple[int, int]], Iterator[tuple[int, int]]]]:
    if which == "r":
        for c in _chunks:
            search = tuple(((n, j) for j in c[0]))
            yield search, ((n, j) for j in c[1])
    elif which == "c":
        for c in _chunks:
            search = tuple(((j, n) for j in c[0]))
            yield search, ((k, n) for k in c[1])



def find_unique_subgrid_groups(grid: Grid, queue: list[Coord], unsolved: set[Coord], debug: bool = False):
    for w in ('r','c'):
        for n in range(9):
            for search, subtract in get_chunks(n, w):
                search_set = reduce(operator.or_, (grid[c] for c in search if c in unsolved), set())
                if not search_set:
                    continue
                subtract_set = reduce(operator.or_, (grid[c] for c in subtract if c in unsolved), set())
                if not subtract_set:
                    continue
                unique = search_set - subtract_set
                if unique:
                    if debug:
                        print(f"  {unique} {'is' if len(unique) == 1 else 'are'} unique to {_debug_which(w)} {n}, cells {search}")
                    update_grid(grid, search, unique, w, queue, unsolved, debug)
                    update_grid(grid, search, unique, 'g', queue, unsolved, debug)
                


def solve(grid: Grid, debug: bool = False):
    queue, unsolved = initialize(grid)
    n = -1
    while unsolved and n < 1000:
        n += 1
        if not queue:
            if debug:
                print("Queue exhausted... finding unique subgrid groups")
            find_unique_subgrid_groups(grid, queue, unsolved, debug)
            if not queue:
                if debug:
                    print("Queue fully exhausted... re-add unsolved cells and start over")
                for c in unsolved:
                    queue.append(c)
        c = queue.pop(0)
        if debug:
            print(f"Iteration {n}: {c} = {grid[c]}")
        if c not in unsolved:
            if debug:
                print("  already solved, skipping")
            continue
        if find_unique(grid, c, queue, unsolved, debug):
            continue
        find_unique_subgroup(grid, c, queue, unsolved, debug)
        if debug:
            print_grid(grid)


def download_grid(level: int = 4, set_id: int | None = None) -> Grid:
    if not 1 <= level <= 4:
        raise ValueError("level should be between 1 (easy) and 4 (evil)")
    if set_id is None:
        import random
        set_id = random.randint(0, 10_450_943_999)
        print(f"random puzzle: {set_id:_}")
    elif not 0 <= set_id <= 10_450_943_999:
        raise ValueError("set_id should be between 0 and 10_450_943_999")
    import urllib.request
    from bs4 import BeautifulSoup

    url = f"https://west.websudoku.com/?level={level}&set_id={set_id}"
    print(f"connect to {url}")
    with urllib.request.urlopen(url) as response:
        html = response.read()

    print("build grid")
    soup = BeautifulSoup(html, "html.parser")
    puzzle = soup.find("table", id="puzzle_grid")
    rows = puzzle.find_all("tr")
    grid = dict()
    for i, row in enumerate(rows):
        cells = row.find_all("td")
        for j, cell in enumerate(cells):
            value = cell.input.get("value")
            grid[(i, j)] = set((value,)) if value is not None else empty

    return grid

def wait_and_return(driver, element_id, element_type = By.ID):
    return WebDriverWait(driver, 10).until(
        ec.presence_of_element_located((element_type, element_id))
    )

def generate_puzzle(
    driver: WebDriver,
    level: int = 4,
    set_id: int | None = None
) -> Grid:
    if not 1 <= level <= 4:
        raise ValueError("level should be between 1 (easy) and 4 (evil)")
    if set_id is None:
        import random
        set_id = random.randint(0, 10_450_943_999)
        print(f"random puzzle: {set_id:_}")
    elif not 0 <= set_id <= 10_450_943_999:
        raise ValueError("set_id should be between 0 and 10_450_943_999")

    url = f"https://west.websudoku.com/?level={level}&set_id={set_id}"
    driver.get(url)
    puzzle = wait_and_return(driver, "puzzle_grid")
    grid = dict()
    for i, row in enumerate(puzzle.find_elements(By.CSS_SELECTOR, 'tr')):
        for j, cell in enumerate(row.find_elements(By.TAG_NAME, 'td')):
            k = cell.find_element(By.TAG_NAME, "input")
            value = k.get_attribute('value')
            c = (i, j)
            grid[c] = set((value,)) if value else empty
    return grid
    
def upload_solutions_to_grid(driver: WebDriver, grid: Grid):
    puzzle = wait_and_return(driver, "puzzle_grid")
    for i, row in enumerate(puzzle.find_elements(By.CSS_SELECTOR, 'tr')):
        for j, cell in enumerate(row.find_elements(By.TAG_NAME, 'td')):
            k = cell.find_element(By.TAG_NAME, "input")
            value = k.get_attribute('value')
            if not value:
                c = (i, j)
                k.send_keys(next(iter(grid[c])))
    submit = driver.find_element(By.NAME, 'submit')
    submit.click()
    try:
        show_stats = wait_and_return(driver, "showstats", By.NAME)
    except TimeoutException:
        print("unable to compare time - the button never appeared!")
    else:
        show_stats.click()


if __name__ == "__main__":
    driver = webdriver.Firefox()
    test_grid = generate_puzzle(driver)
    start = perf_counter()
    solve(test_grid)
    stop = perf_counter()
    print(f"solved in {(stop - start)*1000000:.1f}μs")
    upload_solutions_to_grid(driver, test_grid)
