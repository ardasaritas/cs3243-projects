from collections import deque

def is_complete(assignments): 
    for v in assignments.values(): 
        if v == None: 
            return False
    return True

def is_consistent_val(var, val, assignments, constraints, constraints_graph):
    for b in constraints_graph[var]: 
        if assignments[b] == None: 
            continue
        if constraints[val][assignments[b]]:
            return False
    return True 

def mrv_heuristic(domains, assignments, constraints_graph): 
    candidates = [var for var in assignments.keys() if assignments[var] == None]
    return min(candidates, key=lambda v: len(domains[v])) 


def degree_heuristic(a, b, constraints_graph, candidates): 
    a_unassigned = sum(1 for var in constraints_graph[a] if var in candidates)
    b_unassigned = sum(1 for var in constraints_graph[b] if var in candidates)
    if a_unassigned > b_unassigned: 
        return a 
    else:
        return b

def check_single_constraint(val_a, val_b, constraint):  
    return not constraint[val_a][val_b]
            
def lcv_heuristic(domains, var, assignments, constraints, constraints_graph): 
    candidates = [v for v in constraints_graph[var] if assignments[v] == None]
    count = {dom_val : 0 for dom_val in domains[var]}
    for value in domains[var]: 
        for c in candidates: 
            for val in domains[c]: 
                if check_single_constraint(val, value, constraints):
                    count[value] += 1
    
    return sorted(count, key=count.get, reverse = True)

def inference(domains, var , assignments, constraints_graph, constraints): 
    candidates = [c for c in constraints_graph[var] if assignments[c] is None]
    pruned_list = set()
    for c in candidates: 
        for val in domains[c]:
            if not check_single_constraint(val, assignments[var], constraints):
                pruned_list.add((c, val))

    for p in pruned_list:
        domains[p[0]].remove(p[1])
        
    for domain in domains.values():
        if len(domain) == 0: 
            undo_prunings(pruned_list, domains)
            return None 
    return pruned_list 

def undo_prunings(pruned_list, domains): 
    for p in pruned_list:
        domains[p[0]].add(p[1])
        

def backtrack(domains, assignments, constraints, constraints_graph): 
    if is_complete(assignments): 
        return assignments
    var = mrv_heuristic(domains, assignments, constraints_graph)
    for val in lcv_heuristic(domains, var, assignments, constraints, constraints_graph): 
        if is_consistent_val(var, val, assignments, constraints, constraints_graph):
            assignments[var] = val
            inferences = inference(domains, var, assignments, constraints_graph, constraints)
            if inferences != None: 
                result = backtrack(domains, assignments, constraints, constraints_graph)
                if result != None: 
                    return result
                undo_prunings(inferences, domains)
            assignments[var] = None
    return None

def region_obstacle_check(size, row_pos, col_pos, board):
    for s in range(size): 
        for i in range(size): 
            if board[row_pos + s][col_pos + i] == 1: 
                return True 
    return False

def generate_coverage(placements):
    covers = [set() for _ in range(len(placements))]

    for i, (s, r, c) in enumerate(placements): 
        for k in range(s): 
            for j in range(s):
                covers[i].add((r + k, c + j))
    
    return covers


def solve_CSP(input):
    rows = input["rows"]
    cols = input["cols"]
    square_count = input["square_count"]
    max_size = input["max_square_size"]
    obstacles = set(input["obstacles"])
    
    variables = ["S" + str(j) for j in range(square_count)]
    assignments = {var : None for var in variables}

    board = [[0 for _ in range(cols)] for _ in range(rows)]
    for r,c in obstacles: 
        board[r][c] = 1

    
    legal_placements = []
    for s in range(1, min(max_size, rows, cols) + 1): 
        for r in range(rows - s + 1):
            for c in range(cols - s + 1): 
                if region_obstacle_check(s, r, c, board) == False: 
                    legal_placements.append((s,r,c))

    set_coverage = generate_coverage(legal_placements)
    constraints = [[False for _ in range(len(legal_placements))] for _ in range(len(legal_placements))]
    for i in range(len(legal_placements)):
        constraints[i][i] = True

    for l in range(len(legal_placements)): 
        for p in range(l + 1, len(legal_placements)): 
            if set_coverage[l].intersection(set_coverage[p]) and l != p:
                constraints[l][p] = True
                constraints[p][l] = True

    domains = {var : set(range(len(legal_placements))) for var in variables}

    constraints_graph = {var : set() for var in variables}
    for a in variables:
        for b in variables: 
            if a != b: 
                constraints_graph[a].add(b)
                constraints_graph[b].add(a)

    result = backtrack(domains, assignments, constraints, constraints_graph)

    if result == None: 
        return None
    else: 
        solution = []
        for variable in sorted(result.keys()):
            id = result[variable]
            s, r, c = legal_placements[id]
            solution.append((s, r, c))
        return solution
    

if __name__ == "__main__":
    # Example test input (customize as needed)
    test_input = {
        'rows': 4,
        'cols': 8,
        'square_count': 8,
        'max_square_size': 4,
        'obstacles': [(3, 0), (1, 2), (3, 7)]
    }

    print("----- TEST INPUT -----")
    print(test_input)
    print("----------------------\n")

    result = solve_CSP(test_input)

    if result is None:
        print("No solution found.")
    else:
        print("----- SOLUTION (size, row, col) -----")
        print(result)
