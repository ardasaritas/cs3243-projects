# Project 1: Search

Pathfinding in a dungeon grid using uninformed and informed search.

## Part 1: Uninformed Search

| File | Algorithm |
|------|-----------|
| `project-1-1-bfs.py` | Breadth-First Search |
| `project-1-1-dfs.py` | Depth-First Search |
| `project-1-1-ucs.py` | Uniform-Cost Search |

## Part 2: A* with Special Abilities

`project-1-2.py` extends the dungeon with two abilities:

- **Flash**: slide in a direction until hitting a wall (cost: 10 + 2 per step + creep damage)
- **Nuke**: neutralise all creeps within Manhattan distance 10 from placement (cost: 50)

Heuristic: 2x the minimum Manhattan distance to any goal (admissible, since minimum step cost is 2).
