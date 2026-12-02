import math
def alpha_beta_search(state, tree, utilities):
    best_val = -math.inf
    best_action = None
    alpha = -math.inf
    beta = math.inf
    pruned = []
    for action, next_state in tree.get(state, {}).items():
        val = min_value(next_state, alpha, beta, tree, utilities, pruned)
        if val > best_val:
            best_val = val
            best_action = action
        alpha = max(alpha, best_val)
 return best_action, best_val, pruned
def max_value(state, alpha, beta, tree, utilities, pruned):
    if state in utilities:
        return utilities[state]
    v = -math.inf
    for action, next_state in tree.get(state, {}).items():
        v = max(v, min_value(next_state, alpha, beta, tree, utilities, pruned))
        if v >= beta:
            pruned.append(f"MAX({state}) after '{action}'")
            return v
        alpha = max(alpha, v)
    return v


def min_value(state, alpha, beta, tree, utilities, pruned):
    if state in utilities:
        return utilities[state]
    v = math.inf
    for action, next_state in tree.get(state, {}).items():
        v = min(v, max_value(next_state, alpha, beta, tree, utilities, pruned))
        if v <= alpha:
            pruned.append(f"MIN({state}) after '{action}'")
            return v
        beta = min(beta, v)
    return v
if __name__ == "__main__":
    # Standard 2-ply game tree structure
    tree_2ply = {
        'A': {'Left': 'B', 'Middle': 'C', 'Right': 'D'},
        'B': {'b1': 'L1', 'b2': 'L2', 'b3': 'L3'},
        'C': {'c1': 'L4', 'c2': 'L5', 'c3': 'L6'},
        'D': {'d1': 'L7', 'd2': 'L8', 'd3': 'L9'},
    }
    test_cases = [
        (
            "Test Case 1: Standard Alpha Cutoff (Russell & Norvig Classic Tree)",
            tree_2ply,
            {'L1': 3, 'L2': 12, 'L3': 8, 'L4': 2, 'L5': 4, 'L6': 6, 'L7': 14, 'L8': 5, 'L9': 2}
        ),
        (
            "Test Case 2: Best Move Ordering (Maximum Pruning)",
            tree_2ply,
            {'L1': 10, 'L2': 12, 'L3': 15, 'L4': 5, 'L5': 8, 'L6': 9, 'L7': 2, 'L8': 4, 'L9': 7}
        ),
        (
            "Test Case 3: Worst Move Ordering (No Pruning Occurs)",
            tree_2ply,
            {'L1': 1, 'L2': 2, 'L3': 3, 'L4': 4, 'L5': 5, 'L6': 6, 'L7': 7, 'L8': 8, 'L9': 9}
        ),
        (
            "Test Case 4: Immediate Terminal State (0-Ply Tree)",
            {'A': {}},
            {'A': 42}
        ),
        (
            "Test Case 5: 3-Ply Tree with Both Alpha & Beta Cutoffs",
            {
                'A': {'a1': 'B', 'a2': 'C'},
                'B': {'b1': 'D', 'b2': 'E'},
                'C': {'c1': 'F', 'c2': 'G'},
                'D': {'d1': 'L1', 'd2': 'L2'},
                'E': {'e1': 'L3', 'e2': 'L4'},
                'F': {'f1': 'L5', 'f2': 'L6'},
                'G': {'g1': 'L7', 'g2': 'L8'},
            },
            {'L1': 5, 'L2': 6, 'L3': 7, 'L4': 4, 'L5': 3, 'L6': 8, 'L7': 2, 'L8': 9}
        )
    ]


    for title, tree, utils in test_cases:
        action, val, pruned = alpha_beta_search('A', tree, utils)
        prune_str = ", ".join(pruned) if pruned else "None"
        print(f"{title}")
        print(f"  Best Action: {action} | Value: {val} | Pruned At: {prune_str}\n")
