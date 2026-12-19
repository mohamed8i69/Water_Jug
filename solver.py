"""Water Jug problem: state space and search algorithms, written from scratch."""
import heapq
import time
from collections import deque
from math import gcd

ALGORITHMS = ["BFS", "DFS", "IDS", "UCS"]


def successors(state, caps):
    """Yield (action, new_state, cost). Cost = liters of water moved."""
    x, y = state
    a, b = caps
    ab = min(x, b - y)          # amount that can be poured from jug 1 to 2
    ba = min(y, a - x)          # amount that can be poured from jug 2 to 1
    moves = [
        ("Fill jug 1", (a, y), a - x),
        ("Fill jug 2", (x, b), b - y),
        ("Empty jug 1", (0, y), x),
        ("Empty jug 2", (x, 0), y),
        ("Pour jug 1 -> jug 2", (x - ab, y + ab), ab),
        ("Pour jug 2 -> jug 1", (x + ba, y - ba), ba),
    ]
    for action, new_state, cost in moves:
        if new_state != state:  # skip actions that change nothing
            yield action, new_state, cost


def is_solvable(caps, target):
    """Target must fit in a jug and be a multiple of gcd(capacities)."""
    return 0 <= target <= max(caps) and target % gcd(*caps) == 0


# A node is (state, parent_node, action, cost_so_far)
def build_path(node):
    path = []
    while node:
        state, parent, action, cost = node
        path.append((action, state, cost))
        node = parent
    return path[::-1]


def bfs_or_dfs(caps, target, use_queue):
    frontier = deque([((0, 0), None, "Start", 0)])
    seen = {(0, 0)}             # used by BFS to avoid duplicates
    explored = set()
    expanded = 0
    while frontier:
        node = frontier.popleft() if use_queue else frontier.pop()
        state = node[0]
        if state in explored:
            continue
        if target in state:
            return build_path(node), expanded
        explored.add(state)
        expanded += 1
        children = list(successors(state, caps))
        if not use_queue:
            children.reverse()  # so DFS tries the first action first
        for action, child, cost in children:
            if child in explored or (use_queue and child in seen):
                continue
            seen.add(child)
            frontier.append((child, node, action, node[3] + cost))
    return None, expanded


def ids(caps, target):
    expanded = 0
    limit = 0
    while True:
        stack = [(((0, 0), None, "Start", 0), 0)]
        best = {(0, 0): 0}      # shallowest depth each state was reached at
        cutoff = False
        while stack:
            node, depth = stack.pop()
            state = node[0]
            if depth > best[state]:
                continue
            if target in state:
                return build_path(node), expanded
            if depth == limit:
                cutoff = True
                continue
            expanded += 1
            for action, child, cost in reversed(list(successors(state, caps))):
                if depth + 1 < best.get(child, float("inf")):
                    best[child] = depth + 1
                    stack.append(((child, node, action, node[3] + cost), depth + 1))
        if not cutoff:
            return None, expanded
        limit += 1


def ucs(caps, target):
    order = 0                   # tie breaker for the priority queue
    frontier = [(0, order, ((0, 0), None, "Start", 0))]
    explored = set()
    expanded = 0
    while frontier:
        g, _, node = heapq.heappop(frontier)
        state = node[0]
        if state in explored:
            continue
        if target in state:
            return build_path(node), expanded
        explored.add(state)
        expanded += 1
        for action, child, cost in successors(state, caps):
            if child not in explored:
                order += 1
                heapq.heappush(frontier, (g + cost, order, (child, node, action, g + cost)))
    return None, expanded


def solve(name, caps, target):
    start = time.perf_counter()
    if name == "BFS":
        path, expanded = bfs_or_dfs(caps, target, True)
    elif name == "DFS":
        path, expanded = bfs_or_dfs(caps, target, False)
    elif name == "IDS":
        path, expanded = ids(caps, target)
    else:
        path, expanded = ucs(caps, target)
    ms = (time.perf_counter() - start) * 1000
    return {"name": name, "path": path, "expanded": expanded, "time": ms,
            "steps": len(path) - 1 if path else None,
            "cost": path[-1][2] if path else None}


def validate(a, b, target):
    """Convert user input to integers. Raises ValueError with a clear message."""
    try:
        a, b, target = int(a), int(b), int(target)
    except ValueError:
        raise ValueError("Please enter whole numbers only.")
    if not (1 <= a <= 100 and 1 <= b <= 100):
        raise ValueError("Capacities must be between 1 and 100.")
    if target < 0:
        raise ValueError("Target cannot be negative.")
    if not is_solvable((a, b), target):
        raise ValueError(f"No solution: target must be <= {max(a, b)} "
                         f"and a multiple of {gcd(a, b)}.")
    return (a, b), target
