from typing import List, Tuple
from enum import Enum
import heapq

class Action(Enum):
    UP = 0
    DOWN = 1
    LEFT = 2
    RIGHT = 3
    FLASH = 4
    NUKE = 5

def isFlashActivated(state): return state[3]

def expand(state, rows, cols, obstacles, global_creeps): 
    result = []

    if not isFlashActivated(state): 
        # normal actions
        if state[0] > 0 and (state[0] - 1, state[1]) not in obstacles: 
            result.append(((state[0] - 1, state[1], state[2], False, state[4], state[5]), 4 + creeps(state[0] - 1, state[1], state[5], global_creeps), Action.UP))
        if state[0] < rows - 1 and (state[0] + 1, state[1]) not in obstacles: 
            result.append(((state[0] + 1, state[1], state[2], False, state[4], state[5]), 4 + creeps(state[0] + 1, state[1], state[5], global_creeps), Action.DOWN))
        if state[1] > 0 and (state[0], state[1] - 1) not in obstacles:
            result.append(((state[0], state[1] - 1, state[2], False, state[4], state[5]), 4 + creeps(state[0], state[1] - 1, state[5], global_creeps), Action.LEFT))
        if state[1] < cols - 1 and (state[0], state[1] + 1) not in obstacles:
            result.append(((state[0], state[1] + 1, state[2], False, state[4], state[5]), 4 + creeps(state[0], state[1] + 1, state[5], global_creeps), Action.RIGHT))
        if state[2] > 0: # if we have flashes
            result.append(((state[0], state[1], state[2] - 1, True, state[4], state[5]), 10, Action.FLASH))
        if state[4] > 0: # if we have nukes
            new_nuke_pos = addNuke(state[0], state[1], state[5])
            result.append(((state[0], state[1], state[2], False, state[4] - 1, new_nuke_pos), 50, Action.NUKE))
    else: 
        cost = 0
        tr, tc = state[0], state[1]
        steps = 0

        while tr > 0 and (tr - 1, tc) not in obstacles: 
            tr, tc = tr - 1, tc # move
            steps += 1
            cost += 2 + creeps(tr, tc, state[5], global_creeps)
        if steps > 0 : result.append(((tr, tc, state[2], False, state[4], state[5]), cost, Action.UP))
        tr, tc = state[0], state[1]
        cost = 0
        steps = 0
            
        while tr < rows - 1 and (tr + 1, tc) not in obstacles: 
            tr, tc = tr + 1, tc
            steps += 1
            cost += 2 + creeps(tr, tc, state[5], global_creeps)
        if steps > 0 : result.append(((tr, tc, state[2], False, state[4], state[5]), cost, Action.DOWN))
        tr, tc = state[0], state[1]
        cost = 0
        steps = 0

        while tc > 0 and (tr, tc - 1) not in obstacles: 
            tr, tc = tr, tc - 1
            steps += 1
            cost += 2 + creeps(tr, tc, state[5], global_creeps)
        if steps > 0 : result.append(((tr, tc, state[2], False, state[4], state[5]), cost, Action.LEFT))
        tr, tc = state[0], state[1]
        cost = 0 
        steps = 0

        while tc < cols - 1 and (tr, tc + 1) not in obstacles: 
            tr, tc = tr, tc + 1
            steps += 1
            cost += 2 + creeps(tr, tc, state[5], global_creeps)
        if steps > 0 : result.append(((tr, tc, state[2], False, state[4], state[5]), cost, Action.RIGHT))
        tr, tc = state[0], state[1]
        cost = 0 
        steps = 0

    return result

def getPath(parent, goal) -> list[int]:
    path = []
    state = goal
    while state is not None: 
        parent_state, action = parent[state]
        if parent_state == None: 
            break
        path.append(action.value)
        state = parent_state
    path.reverse()
    return path

def h(r, c, goals): 
    # 2x manhattan
    return 2 * min(abs(r - gr) + abs(c - gc) for (gr, gc) in goals)

def creeps(r, c, nuke_pos, global_creeps):
    for tr, tc in nuke_pos: 
        if abs(r - tr) + abs(c - tc) <= 10: 
            return 0
    return global_creeps.get((r, c), 0)

def addNuke(r, c, nuke_pos):
    if (r, c) in nuke_pos:
        return nuke_pos
    return tuple(nuke_pos + ((r, c),))

def search(dct) -> list[int]:
    """
    Finds the optimal path or decision in a dungeon scenario based on the given game state.

    Parameters:
    - dct (dict): A dictionary containing the following keys:
        - "cols" (int): The number of columns in the dungeon grid.
        - "rows" (int): The number of rows in the dungeon grid.
        - "obstacles" (List[Tuple[int, int]]): A list of (x, y) positions that represent impassable obstacles.
        - "creeps" (List[List[int]]): A list of cells with creeps, where each entry is [x, y, num_creeps].
                                      All other non-obstacle positions not listed here contain 0 creeps.
        - "start" (Tuple[int, int]): The starting (x, y) position in the dungeon.
        - "goals" (List[Tuple[int, int]]): A list of (x, y) positions representing rune goal locations.
        - "num_flash_left" (int): The number of times the FLASH ability can be used.
        - "num_nuke_left" (int): The number of times the NUKE ability can be used.

    Returns:
    - List[int]: A list of integers representing the actions or steps taken as output from the search logic.
    """

    rows = dct["rows"]
    cols = dct["cols"]

    obstacles = {tuple(o) for o in dct["obstacles"]}
    global_creeps = {(r, c): num for r, c, num in dct["creeps"]}

    start = tuple(dct["start"])
    goals = {tuple(g) for g in dct["goals"]}

    flash_left = dct["num_flash_left"]
    nuke_left = dct["num_nuke_left"]    
    flash_next = False
    nuke_pos = () # tuple[tuple[int, int]]
    r, c = start 

    state = (r, c, flash_left, flash_next, nuke_left, nuke_pos)

    if (state[0], state[1]) in obstacles or not goals:
        return []
    
    if (state[0], state[1]) in goals: 
        return []
    
    frontier = []
    heapq.heappush(frontier, (0 + h(state[0], state[1], goals), state))
    reached = {state: 0}
    parent = {state: (None, None)}

    while frontier: 
        f, current = heapq.heappop(frontier)
        g = reached[current]

        if f > g + h(current[0], current[1], goals): 
            continue

        if (current[0], current[1]) in goals:
            return getPath(parent, current)
        
        children = expand(current, rows, cols, obstacles, global_creeps)
        for child, cost, action in children:
            g_child = g + cost
            if child not in reached or g_child < reached[child]:
                reached[child] = g_child
                parent[child] = (current, action)
                f_child = g_child + h(child[0], child[1], goals)
                heapq.heappush(frontier, (f_child, child))
    
    return []