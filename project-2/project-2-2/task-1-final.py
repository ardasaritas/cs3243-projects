import random

def random_initial_state(count, values): 
    state = [[] for _ in range(count)]

    shuffled = values[:]
    random.shuffle(shuffled)
    for i, val in enumerate(shuffled): 
        state[i % count].append(val)

    return state

def eval_fn(minSum, maxSum, subset_sums, subset_value_counts): 
    total_duplicate = 0
    exceed_boundary = 0

    for total in subset_sums: 
        if total > maxSum: 
            exceed_boundary += total - maxSum
        elif total < minSum: 
            exceed_boundary += minSum - total

    for frequency_table in subset_value_counts.values(): 
        for count in frequency_table.values():
            total_duplicate += count - 1

    return (total_duplicate, exceed_boundary)

def exceed_boundary(minSum, maxSum, sum_val): 
    # total sum of how far we are from boundaries
    return max(0, sum_val - maxSum) + max(0, minSum - sum_val)

def duplicate_change(val, source, dest, subset_value_counts): 
    result = 0
    # if source has a duplicate, we are removing it, thus -1
    if subset_value_counts[source].get(val, 0) > 1: 
        result -= 1 
    # if the destination has that element already, we get a duplicate again
    if subset_value_counts[dest].get(val, 0) > 0: 
        result += 1
    return result

def calculate_cost(val, source, dest, subset_sums, subset_value_counts, curr_duplicate, cur_exceed, minSum, maxSum): 
    source_sum, dest_sum = subset_sums[source], subset_sums[dest]
    exceed_change = exceed_boundary(minSum, maxSum, source_sum - val) - exceed_boundary(minSum, maxSum, source_sum) + exceed_boundary(minSum, maxSum, dest_sum + val) - exceed_boundary(minSum, maxSum, dest_sum)
    return (curr_duplicate + duplicate_change(val, source, dest, subset_value_counts), cur_exceed + exceed_change)


def highest_valued_successor(current_cost, subset_sums, subset_value_counts, minSum, maxSum): 
    # for every subset, look up duplicates, try to remove
    for source, subset in subset_value_counts.items():
        duplicates = [val for val, cnt in subset.items() if cnt > 1]

        if not duplicates:
            continue
        
        for val in duplicates: 
            candidates = []

            for i, subset in subset_value_counts.items():
                 if subset.get(val, 0) == 0 and i != source: 
                     candidates.append(i)

            # for candidates, if the value we propose to move does not exist, we do not create a duplicate
            # thus we try those first (subsets from above loop), later, we try the rest
            for j, subset in subset_value_counts.items():
                 if subset.get(val, 0) > 0 and j != source: 
                     candidates.append(j)

            
            for candidate in candidates:
                successor_cost = calculate_cost(val, source, candidate, subset_sums, subset_value_counts, current_cost[0], current_cost[1], minSum, maxSum)
                if successor_cost < current_cost:
                    return ((val, source, candidate), successor_cost)

    # if no duplicates, we try to improve with boundary adjustment and keep duplicate state
    for source, subset in subset_value_counts.items():
        for val in subset.keys():
            for j in range(len(subset_sums)):
                if j == source:
                    continue
                if duplicate_change(val, source, j, subset_value_counts) > 0:
                    continue
                successor_cost = calculate_cost(val, source, j, subset_sums, subset_value_counts, current_cost[0], current_cost[1], minSum, maxSum)
                if successor_cost < current_cost:
                    return ((val, source, j), successor_cost) 

    return None




def transition(current, subset_sums, subset_value_counts, move): 
    value, A, B = move

    subset_sums[A] -= value
    subset_sums[B] += value

    subset_value_counts[A][value] -= 1
    if subset_value_counts[A][value] == 0: del subset_value_counts[A][value]
    subset_value_counts[B][value] = subset_value_counts[B].get(value, 0) + 1

    current[A].remove(value)
    current[B].append(value)

def hill_climb(initial_state, eval_fn, highest_valued_successor, max_iterations, minSum, maxSum, subset_sums, subset_value_counts):
    current = initial_state
    count_sideways = 0
    iteration_per_climb = 0

    max_sideways = 100

    current_cost = eval_fn(minSum, maxSum, subset_sums, subset_value_counts)
    
    while iteration_per_climb <= max_iterations: 
        iteration_per_climb += 1
        if current_cost == (0,0): return current

        result = highest_valued_successor(current_cost, subset_sums, subset_value_counts, minSum, maxSum)
        if result is None: 
            return current
        
        move, neighbour_cost = result

        if neighbour_cost < current_cost or (neighbour_cost == current_cost and count_sideways < max_sideways):
            transition(current, subset_sums, subset_value_counts, move)
            count_sideways = 0 if neighbour_cost < current_cost else (count_sideways + 1)
            current_cost = neighbour_cost
        else: 
            return current

    return current

def random_restart_hill_climb(random_initial_state, eval_fn, highest_valued_successor, count, values, max_restarts, max_iterations, minSum, maxSum):
    current = None
    restart_count = 0

    while restart_count < max_restarts:
        restart_count += 1 
        current = random_initial_state(count, values)
        
        subset_sums = [sum(subset) for subset in current]
        
        # subset_value_counts = {i: {value : subset.count(value) for value in subset} for i, subset in enumerate(current)} 
        subset_value_counts = {}

        for i, subset in enumerate(current):
            freq = {}
            for value in subset:
                freq[value] = freq.get(value, 0) + 1
            subset_value_counts[i] = freq

        current = hill_climb(current, eval_fn, highest_valued_successor, max_iterations, minSum, maxSum, subset_sums, subset_value_counts)
        if eval_fn(minSum, maxSum, subset_sums, subset_value_counts) == (0, 0): break
    
    return current
    

def local_search(testCase: dict, max_restarts: int = 1000, max_iterations: int = 10000, debug: bool = False) -> list:
    """
    Performs a random-restart hill climbing search for the CSP defined in testCase.

    Args:
        testCase (dict): A dictionary containing:
            - "count": Number of partitions needed.
            - "values": List of values to be partitioned.
            - "minSum": The minimum size of each partition
            - "maxSum": The maximum size of each partition.
        max_restarts (int): Max number of random restarts allowed.
        max_iterations (int): Max total hill climbing iterations allowed.
        debug (bool): If True, prints debug output.

    Returns:
        list: A list of partition solutions (one representative element per subset).
    """

    count, values, minSum, maxSum = testCase["count"], testCase["values"], testCase["minSum"], testCase["maxSum"]
    return random_restart_hill_climb(random_initial_state, eval_fn, highest_valued_successor, count, values, max_restarts, max_iterations, minSum, maxSum)