import heapq


def reconstruct_path(parent, current):
    path = []
    while current is not None:
        path.append(current)
        current = parent[current]
    path.reverse()
    return path


def a_star(graph, heuristic, start, goal):
    # Validate start and goal nodes exist in the graph
    if start not in graph:
        print(f"Invalid start node '{start}'. No path exists.")
        return None, None
    if goal not in graph:
        print(f"Goal node '{goal}' does not exist in the graph. No path exists.")
        return None, None

    # 1. Create an empty priority queue OPEN: stores (f_score, tie_breaker, node)
    open_set = []
    counter = 0

    # 2-5. Initialize start node values
    g = {start: 0}
    f = {start: heuristic.get(start, 0)}
    parent = {start: None}
    heapq.heappush(open_set, (f[start], counter, start))

    # 6. WHILE OPEN is not empty
    while open_set:
        # 6a. Remove the node current with the lowest priority
        current_f, _, current = heapq.heappop(open_set)

        # Skip stale queue entries if a better path was already found
        if current_f > f.get(current, float('inf')):
            continue

        # 6b. IF current = goal
        if current == goal:
            path = reconstruct_path(parent, current)
            total_cost = g[goal]
            print(f"Path found: {' -> '.join(path)}")
            print(f"Total cost: {total_cost}")
            return path, total_cost

        # 6c. FOR each neighbour of current
        for neighbour, cost in graph.get(current, {}).items():
            tentative_g = g[current] + cost

            if neighbour not in g or tentative_g < g[neighbour]:
                parent[neighbour] = current
                g[neighbour] = tentative_g
                f[neighbour] = tentative_g + heuristic.get(neighbour, 0)
                counter += 1
                heapq.heappush(open_set, (f[neighbour], counter, neighbour))

    # 7. Display "No path exists"
    print("No path exists")
    return None, None


if __name__ == "__main__":
    base_graph = {
        'A': {'B': 1, 'C': 2, 'H': 7},
        'B': {'D': 4, 'E': 6},
        'C': {'F': 3, 'G': 2},
        'D': {'E': 7},
        'E': {},
        'F': {'H': 1},
        'G': {'H': 2},
        'H': {}
    }

    base_heuristic = {
        'A': 5, 'B': 3, 'C': 4, 'D': 2,
        'E': 6, 'F': 3, 'G': 1, 'H': 0
    }

    disconnected_graph = {
        'A': {'B': 2},
        'B': {'A': 2},
        'C': {}
    }

    disconnected_heuristic = {
        'A': 2,
        'B': 1,
        'C': 0
    }

    test_cases = [
        ("Test case 1 – Find the optimal path", base_graph, base_heuristic, 'A', 'H'),
        ("Test case 2 – Start node is the goal node", base_graph, base_heuristic, 'A', 'A'),
        ("Test case 3 – Find a path to an intermediate node", base_graph, base_heuristic, 'A', 'D'),
        ("Test case 4 – Find a path through another branch", base_graph, base_heuristic, 'A', 'F'),
        ("Test case 5 – Goal node does not exist", base_graph, base_heuristic, 'A', 'Z'),
        ("Test case 6 – Goal node is disconnected", disconnected_graph, disconnected_heuristic, 'A', 'C'),
        ("Test case 7 – Direct path versus alternative path", base_graph, base_heuristic, 'A', 'H'),
        ("Test case 8 – Invalid start node", base_graph, base_heuristic, 'X', 'H'),
    ]

    for title, g_data, h_data, start_node, goal_node in test_cases:
        print(f"=== {title} (Start: {start_node}, Goal: {goal_node}) ===")
        a_star(g_data, h_data, start_node, goal_node)
        print("-" * 60 + "\n")

