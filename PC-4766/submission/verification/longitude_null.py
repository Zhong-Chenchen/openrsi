"""Fixed-axis probabilities for independently randomized pole longitudes."""
import math


def prob_hit(a, b, threshold=0.8):
    """Return P(|a cos(phi) + b| >= threshold) for uniform phi and a >= 0."""
    if a < 1e-15:
        return float(abs(b) >= threshold)
    upper = (threshold - b) / a
    lower = (-threshold - b) / a
    positive = math.acos(min(1.0, max(-1.0, upper))) / math.pi
    negative = 1.0 - math.acos(min(1.0, max(-1.0, lower))) / math.pi
    return min(1.0, max(0.0, positive + negative))


def poisson_binomial_tail(probabilities, threshold):
    """Convolve the Bernoulli masses and retain the inclusive upper tail."""
    pmf = [1.0]
    for probability in probabilities:
        updated = [0.0] * (len(pmf) + 1)
        for count, mass in enumerate(pmf):
            updated[count] += mass * (1 - probability)
            updated[count + 1] += mass * probability
        pmf = updated
    return sum(pmf[threshold:])
