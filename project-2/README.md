# Project 2: Constraint Satisfaction

## Part 1: Backtracking CSP Solver

`solution-csp.py` solves general binary CSPs using:

- MRV (Minimum Remaining Values) for variable ordering
- LCV (Least Constraining Value) for value ordering
- Forward checking with undo on backtrack

Entry point: `solve_CSP(input_dict)` returns a valid assignment or `None`.

## Part 2: CSP Variants

- `task-1-final.py`: Random-restart hill climbing for a set-partitioning problem. Minimises duplicate values across subsets and sum boundary violations.
- `task-2.py`: Backtracking CSP solver with an alternative constraint representation.
