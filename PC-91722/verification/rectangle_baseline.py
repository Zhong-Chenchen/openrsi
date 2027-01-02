"""Independently integrate the known separated rectangular ground state."""
from math import cosh, isclose, sinh, tanh
from platform import python_version


def root(length, beta):
    lower, upper = 0.0, beta + 2 / length
    for _ in range(85):
        mid = (lower + upper) / 2
        if mid * tanh(mid * length / 2) < beta:
            lower = mid
        else:
            upper = mid
    return (lower + upper) / 2


def integrated(length, beta):
    k = root(length, beta)
    mass = (length + sinh(k * length) / k) / 2
    energy = (sinh(k * length) / k - length) * k**2 / 2
    boundary = 2 * cosh(k * length / 2) ** 2
    quotient = (energy - beta * boundary) / mass
    assert isclose(quotient, -k**2, rel_tol=1e-13, abs_tol=1e-14)
    return quotient


if __name__ == "__main__":
    print("Python", python_version(), "standard library")
    for strength in (0.01, 0.1, 1.0, 2.5, 5.0, 12.0):
        square = 2 * integrated(1, strength)
        deficits = []
        for height in (0.25, 0.5, 0.9, 1.1, 1.5, 2.0, 4.0):
            rectangle = integrated(height, strength) + integrated(1 / height, strength)
            deficits.append(square - rectangle)
        assert min(deficits) > 0
        print(f"beta={strength:g} square={square:.13g} smallest sampled gap={min(deficits):.9g}")
