def hill_climbing(graph, values, initial_state):
    # Validate initial state
    if initial_state not in graph or initial_state not in values:
        print(f"Invalid initial state '{initial_state}'.")
        return None, None

    # 1. current = initial_state
    current = initial_state
    path = [current]

    # 2. WHILE current has neighbours
    while graph.get(current):
        # 2a. best_neighbour = current
        best_neighbour = current

        # 2b. FOR each neighbour of current
        for neighbour in graph[current]:
            if values[neighbour] > values[best_neighbour]:
                best_neighbour = neighbour

        # 2c. IF best_neighbour = current: BREAK
        if best_neighbour == current:
            break
        # 2d. ELSE: current = best_neighbour
        else:
            current = best_neighbour
            path.append(current)

    # 3 & 4. Display final state and its evaluation value
    print(f"Path followed: {' -> '.join(path)}")
    print(f"Final State: {current}")
    print(f"Evaluation Value: {values[current]}")
    return current, values[current]


if __name__ == "__main__":
    test_cases = [
        (
            "Test case 1 – Normal hill climbing",
            {
                'A': ['B', 'C'],
                'B': ['D', 'E'],
                'C': ['F', 'G'],
                'D': [], 'E': [], 'F': [], 'G': []
            },
            {
                'A': 2, 'B': 4, 'C': 5,
                'D': 7, 'E': 6, 'F': 8, 'G': 9
            },
            'A'
        ),
        (
            "Test case 2 – Initial state is the best state",
            {
                'A': ['B', 'C'],
                'B': [],
                'C': []
            },
            {'A': 10, 'B': 5, 'C': 7},
            'A'
        ),
        (
            "Test case 3 – Single neighbouring state",
            {
                'A': ['B'],
                'B': []
            },
            {'A': 3, 'B': 8},
            'A'
        ),
        (
            "Test case 4 – Local maximum",
            {
                'A': ['B', 'C'],
                'B': ['D'],
                'C': ['E'],
                'D': [],
                'E': []
            },
            {'A': 3, 'B': 8, 'C': 5, 'D': 6, 'E': 10},
            'A'
        ),
        (
            "Test case 5 – Plateau",
            {
                'A': ['B', 'C'],
                'B': [],
                'C': []
            },
            {'A': 5, 'B': 5, 'C': 5},
            'A'
        ),
        (
            "Test case 6 – All neighbouring states have lower values",
            {
                'A': ['B', 'C'],
                'B': [],
                'C': []
            },
            {'A': 9, 'B': 6, 'C': 4},
            'A'
        ),
        (
            "Test case 7 – Multiple neighbouring states",
            {
                'A': ['B', 'C', 'D'],
                'B': [],
                'C': [],
                'D': []
            },
            {'A': 2, 'B': 5, 'C': 9, 'D': 7},
            'A'
        ),
        (
            "Test case 8 – Initial state has no neighbours",
            {'A': []},
            {'A': 5},
            'A'
        ),
        (
            "Test case 9 – Invalid initial state",
            {
                'A': ['B'],
                'B': []
            },
            {'A': 3, 'B': 8},
            'X'
        ),
        (
            "Test case 10 – Local maximum versus global maximum",
            {
                'A': ['B', 'C'],
                'B': ['D'],
                'C': ['E'],
                'D': [],
                'E': []
            },
            {'A': 2, 'B': 8, 'C': 4, 'D': 6, 'E': 10},
            'A'
        ),
    ]

    for title, g_data, val_data, start in test_cases:
        print(f"=== {title} (Initial State: {start}) ===")
        hill_climbing(g_data, val_data, start)
        print("-" * 60 + "\n")
