from typing import List, Tuple, Set
import heapq

def expand(state, rows, cols, obstacles): 
    """
    Description: 
    Basic idea of this helper function is to expand while traversing and
    not keep the whole global search space in memory, we compute the neighbours a 
    state can reach on go. 

    Complexity: 
        Time: O(1), at most 4 checks will be made. 
        Space: O(1), we do not store beyond a few locals.
    
    Parameters: 
    state: (row, col).
    rows, cols: maze.
    obstacles: {(row, col), ...}.
    
    Returns: 
    List of achievable neighbor states[child]).
    """

    r, c = state
    neighbors = []

    # Up
    if r > 0 and (r - 1, c) not in obstacles: 
        neighbors.append((r - 1, c))

    # Down
    if r < rows - 1 and (r + 1, c) not in obstacles: 
        neighbors.append((r + 1, c))

    # Left
    if c > 0 and (r, c - 1) not in obstacles:
        neighbors.append((r, c - 1))

    # Right
    if c < cols - 1 and (r, c + 1) not in obstacles:
        neighbors.append((r, c + 1))


    return neighbors

def getPath(parent, goal): 
    """
    Reconstruct path from start to goal using a mapping of traversal. 

    Parameters:
      parent: dict[(row, col) -> (row, col)], with parent[start] == None.
      goal: (row, col) target state; present in parent since we call this function when a goal is reached.

    Returns:
      list[(row, col)] from start to goal.

    Complexity:
      Time: O(L), Space: O(L), where L is path length.
    """

    path = []
    state = goal
    while state is not None: 
        path.append(state)
        state = parent.get(state)
    path.reverse()
    return path

# Graph Search Algorithm (Version 2) from lecture notes
def ucs_search(dct) -> List[Tuple[int, int]]:
    """
    Input: 
        dct: dictionary with keys
        - "description": str
        - "rows": int
        - "cols": int
        - "obstacles": List[Tuple[int, int]]
        - "start": Tuple[int, int]
        - "goals": List[Tuple[int, int]]
    """
    rows = int(dct["rows"])
    cols = int(dct["cols"])
    start = tuple(dct["start"])  # (r, c)

    # I have turned these into sets for O(1) lookup. 
    goals = {tuple(g) for g in dct["goals"]}
    obstacles = {tuple(o) for o in dct["obstacles"]}

    # Edge case for if there are no goals or the start is in obstacles
    if start in obstacles or not goals:
        return []
    
    # If start is a goal, no need to traverse. Early exit 
    if start in goals: 
        return [start]

    frontier = [] # min-heap for ucs (djikstra's)
    heapq.heappush(frontier, (0, start))
    reached = {start: 0}
    # Set on first discovery, O(V) memory, O(1) lookup, this keeps the path so far. 
    parent = {start: None}

    while frontier: 
        current_cost, current = heapq.heappop(frontier)
        if current_cost > reached[current]: 
            continue
        
        if current in goals: # early check
            return getPath(parent, current)
        
        children = expand(current, rows, cols, obstacles)
        for child in children:
            child_cost = current_cost + 1 
            if child not in reached or child_cost < reached[child]:
                reached[child] = child_cost
                parent[child] = current
                heapq.heappush(frontier, (child_cost, child))
    
    return []