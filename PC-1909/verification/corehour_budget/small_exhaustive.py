"""Exhaustive small-sample checks of the reverse-suffix theorem."""
from fractions import Fraction
from itertools import permutations


def unique_permutations(values):
    return sorted(set(permutations(range(len(values)))))


def completed_count(order, costs, budget):
    spent = 0
    completed = 0
    for index in order:
        if spent + costs[index] > budget:
            break
        spent += costs[index]
        completed += 1
    return completed


def scoreable_count(order, costs, scoreable, budget):
    spent = 0
    count = 0
    for index in order:
        if spent + costs[index] > budget:
            break
        spent += costs[index]
        count += index in scoreable
    return count


def reverse_stopping_k(order, costs, budget):
    total = sum(costs)
    threshold = total - budget
    suffix = 0
    for k, index in enumerate(reversed(order), 1):
        suffix += costs[index]
        if suffix >= threshold:
            return k
    raise AssertionError("total cost must exceed budget")


def ceil_fraction(value):
    return (value.numerator + value.denominator - 1) // value.denominator


def run():
    cost_vectors = (
        (1, 1, 1, 1, 1),
        (0, 1, 2, 3, 4),
        (0, 0, 0, 1, 9),
        (1, 2, 2, 5, 8),
        (2, 0, 7, 1, 3),
        (1, 3, 6, 10, 15),
    )
    scenarios = 0
    permutations_checked = 0
    tail_checks = 0
    stopping_checks = 0
    expectation_checks = 0
    for costs in cost_vectors:
        total = sum(costs)
        orders = unique_permutations(costs)
        N = len(costs)
        for mask in range(1, 1 << N):
            scoreable = {i for i in range(N) if mask & (1 << i)}
            M = len(scoreable)
            for budget in range(total):
                scenarios += 1
                K_values = []
                score_values = []
                for order in orders:
                    completed = completed_count(order, costs, budget)
                    K = N - completed
                    reverse_k = reverse_stopping_k(order, costs, budget)
                    if K != reverse_k:
                        raise AssertionError((costs, mask, budget, order, K, reverse_k))
                    stopping_checks += 1
                    K_values.append(K)
                    score_values.append(scoreable_count(order, costs, scoreable, budget))
                    permutations_checked += 1
                m_all = Fraction(N * (total - budget), total)
                n_all = ceil_fraction(m_all)
                lower_k = Fraction(n_all) - Fraction(n_all * (n_all - 1), 2) / m_all
                mean_k = Fraction(sum(K_values), len(K_values))
                if mean_k < lower_k:
                    raise AssertionError(("all-slot expectation", costs, budget, mean_k, lower_k))
                expectation_checks += 1
                denominator = len(orders)
                for k in range(n_all):
                    if Fraction(sum(value <= k for value in K_values), denominator) > Fraction(k, 1) / m_all:
                        raise AssertionError(("all-slot tail", costs, budget, k))
                    tail_checks += 1
                for x in range(1, M + 1):
                    observed = Fraction(sum(value >= x for value in score_values), denominator)
                    bound = min(Fraction(1), Fraction(M + 1 - x, M + 1) * Fraction(total, total - budget))
                    if observed > bound:
                        raise AssertionError(("scoreable tail", costs, mask, budget, x, observed, bound))
                    tail_checks += 1
    print("small_exhaustive_reverse_suffix PASS")
    print("cost_vectors", len(cost_vectors), "scenarios", scenarios, "permutations_checked", permutations_checked)
    print("stopping_identity_checks", stopping_checks, "expectation_checks", expectation_checks, "tail_checks", tail_checks)


if __name__ == "__main__":
    run()
