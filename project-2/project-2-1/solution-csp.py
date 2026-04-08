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
        if (var,b) in constraints: 
            if constraints[var, b](val, assignments[b]) != True: 
                return False
        elif (b, var) in constraints: 
            if constraints[b, var](assignments[b], val) != True: 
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

def check_single_constraint(a, b, a_val, b_val, constraints):  
    if (a,b) in constraints: 
        if constraints[a, b](a_val, b_val) != True: 
            return False
    elif (b, a) in constraints: 
        if constraints[b, a](b_val, a_val) != True: 
            return False 
    return True
            
def lcv_heuristic(domains, var, assignments, constraints, constraints_graph): 
    candidates = [v for v in assignments.keys() if assignments[v] == None and v in constraints_graph[var]]
    count = {dom_val : 0 for dom_val in domains[var]}
    for value in domains[var]: 
        for c in candidates: 
            for val in domains[c]: 
                if check_single_constraint(var, c, value, val, constraints):
                    count[value] += 1
    
    return sorted(count, key=count.get, reverse = True)

def inference(domains, var , assignments, constraints_graph, constraints): 
    candidates = [v for v in assignments.keys() if v in constraints_graph[var] and assignments[v] is None]
    pruned_list = set()
    for c in candidates: 
        for val in domains[c]:
            if not check_single_constraint(var, c, assignments[var], val, constraints):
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


def solve_CSP(input_dict):
    """
    Solve the CSP problem with the given domains and constraints
    Args:
        input_dict: {
            "domains": {
                Dict{string: List[int]}
                e.g. "A": List[int],     # this is the domain/possible values of variable A
                     "B": List[int],
                     ...
            },
            "constraints": {
                Dict{(string, string): function}
                    e.g. ("A", "B"): lambda function,
                    ...
            }
        }

    Returns:
        output: Dict{string: int}, dictionary of variable name -> value
            {"A": 3, "B": 1, ...}
    """

    domains = input_dict.get('domains')
    domains = {k: set(v) for k, v in domains.items()}
    
    variables = set(domains.keys())
    
    assignments = {var : None for var in variables}
    constraints = input_dict.get('constraints')
    

    constraints_graph = {var : set() for var in variables}
    for a, b in constraints.keys(): 
        constraints_graph[a].add(b)
        constraints_graph[b].add(a)
    
    for domain in domains.values():
        if len(domain) == 0: 
            return None 
        
    result = backtrack(domains, assignments, constraints, constraints_graph)

    if result == None: 
        return None
    else: 
        return result 