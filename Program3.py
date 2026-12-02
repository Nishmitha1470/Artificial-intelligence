def depth_limited_search(node, goal, graph, limit, path):
    if node == goal:
        return path + [node]
    if limit == 0:
        return "cutoff"
    
    cutoff_occurred = False
    for child in graph.get(node, []):
        if child not in path:
            result = depth_limited_search(child, goal, graph, limit - 1, path + [node])
            if isinstance(result, list):
                return result
            if result == "cutoff":
                cutoff_occurred = True
                
    if cutoff_occurred:
        return "cutoff"
    return "failure"

def iterative_deepening_search(initial, goal, graph, maximum_depth):
    for depth in range(maximum_depth + 1):
        result = depth_limited_search(initial, goal, graph, depth, [])
        if isinstance(result, list):
            return result, depth
    return None, None

def main():
    initial = input("Initial State: ").strip()
    goal = input("Goal State: ").strip()
    max_depth = int(input("Maximum Depth: ").strip())
    
    print("Search Tree (enter 'done' when finished):")
    graph = {}
    while True:
        line = input().strip()
        if line.lower() == 'done' or not line:
            break
        parts = line.split(':')
        node = parts[0].strip()
        children_str = parts[1].strip() if len(parts) > 1 else '-'
        if children_str == '-':
            graph[node] = []
        else:
            graph[node] = [c.strip() for c in children_str.split(',') if c.strip()]
            
    path, depth = iterative_deepening_search(initial, goal, graph, max_depth)
    
    if path:
        print(f"Solution Path: {' -> '.join(path)}")
        print(f"Goal found at depth: {depth}")
    else:
        print(f"Goal not found within maximum depth {max_depth}")

if __name__ == "__main__":
    main()
