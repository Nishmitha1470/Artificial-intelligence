import math
import random


def objective(x):
    return (x - 3) ** 2


def generate_neighbour(current_state):
    return current_state + random.uniform(-1, 1)


def simulated_annealing(
    objective_fn,
    initial_state,
    initial_temperature,
    cooling_rate,
    minimum_temperature,
    maximum_iterations,
    seed=None
):
    if seed is not None:
        random.seed(seed)

    current_state = initial_state
    current_cost = objective_fn(current_state)

    best_state = current_state
    best_cost = current_cost
    temperature = initial_temperature

    for iteration in range(1, maximum_iterations + 1):
        if temperature <= minimum_temperature:
            break

        candidate_state = generate_neighbour(current_state)
        candidate_cost = objective_fn(candidate_state)
        delta = candidate_cost - current_cost

        accepted = False
        if delta < 0:
            accepted = True
        else:
            probability = math.exp(-delta / temperature)
            if random.random() < probability:
                accepted = True

        if accepted:
            current_state = candidate_state
            current_cost = candidate_cost

        if current_cost < best_cost:
            best_state = current_state
            best_cost = current_cost

        temperature = temperature * cooling_rate

    return best_state, best_cost


if __name__ == "__main__":
    test_cases = [
        ("Test Case 1: Initial State at the Optimum", 3, 100, 0.95, 0.01, 500, 1),
        ("Test Case 2: Initial State Below the Optimum", -5, 100, 0.95, 0.01, 500, 42),
        ("Test Case 3: Initial State Above the Optimum", 9, 100, 0.95, 0.01, 500, 7),
        ("Test Case 4: Low Initial Temperature", 0, 1, 0.9, 0.01, 500, 10),
        ("Test Case 5: Fast Cooling Schedule", 10, 100, 0.5, 0.01, 100, 21),
    ]

    for title, init_x, init_t, alpha, min_t, max_iter, seed in test_cases:
        best_x, min_val = simulated_annealing(
            objective, init_x, init_t, alpha, min_t, max_iter, seed
        )
        print(f"=== {title} ===")
        print(f"Best State (x): {best_x:.6f}")
        print(f"Minimum Function Value: {min_val:.8f}")
        print("-" * 55 + "\n")
