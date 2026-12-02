import heapq

GOAL_STATE = (
    ('1', '2', '3'),
    ('4', '5', '6'),
    ('7', '8', '_')
)

GOAL_POSITIONS = {
    GOAL_STATE[r][c]: (r, c)
    for r in range(3)
    for c in range(3)
    if GOAL_STATE[r][c] != '_'
}

class Node:
    def __init__(self, state, parent=None, action=None, g=0):
        self.state = state
        self.parent = parent
        self.action = action
        self.g = g
        self.f = g + manhattan_distance(state)

    def __lt__(self, other):
        return self.f < other.f

def manhattan_distance(state):
    distance = 0
    for r in range(3):
        for c in range(3):
            tile = state[r][c]
            if tile != '_':
                gr, gc = GOAL_POSITIONS[tile]
                distance += abs(r - gr) + abs(c - gc)
    return distance

def get_blank_position(state):
    for r in range(3):
        for c in range(3):
            if state[r][c] == '_':
                return r, c
    return None

def get_actions(state):
    r, c = get_blank_position(state)
    actions = []
    if r > 0:
        actions.append('UP')
    if r < 2:
        actions.append('DOWN')
    if c > 0:
        actions.append('LEFT')
    if c < 2:
        actions.append('RIGHT')
    return actions

def child_node(node, action):
    state = [list(row) for row in node.state]
    r, c = get_blank_position(node.state)
    
    if action == 'UP':
        nr, nc = r - 1, c
    elif action == 'DOWN':
        nr, nc = r + 1, c
    elif action == 'LEFT':
        nr, nc = r, c - 1
    elif action == 'RIGHT':
        nr, nc = r, c + 1

    state[r][c], state[nr][nc] = state[nr][nc], state[r][c]
    new_state = tuple(tuple(row) for row in state)
    return Node(new_state, parent=node, action=action, g=node.g + 1)

def a_star(initial_state):
    start_node = Node(initial_state)
    frontier = []
    heapq.heappush(frontier, start_node)
    explored = set()

    while frontier:
        node = heapq.heappop(frontier)

        if node.state == GOAL_STATE:
            return node

        if node.state not in explored:
            explored.add(node.state)
            for action in get_actions(node.state):
                child = child_node(node, action)
                if child.state not in explored:
                    heapq.heappush(frontier, child)
    return None

def print_board(state):
    for row in state:
        print(" ".join(row))

def print_solution(goal_node):
    if not goal_node:
        print("Failure: No solution found.")
        return

    path = []
    curr = goal_node
    while curr.parent is not None:
        path.append(curr)
        curr = curr.parent
    path.reverse()

    if len(path) == 1:
        print(f"Move: {path[0].action}")
        print_board(path[0].state)
    else:
        for i, step in enumerate(path, 1):
            print(f"Move {i}: {step.action}")
            print_board(step.state)

    print("Goal State Reached")
    print(f"Solution Cost = {goal_node.g}")

def main():
    print("Enter initial state (3 rows, space-separated, use '_' for blank):")
    grid = []
    for _ in range(3):
        row = input().strip().split()
        grid.append(tuple(row))
    
    initial_state = tuple(grid)
    goal_node = a_star(initial_state)
    print()
    print_solution(goal_node)

if __name__ == "__main__":
    main()
