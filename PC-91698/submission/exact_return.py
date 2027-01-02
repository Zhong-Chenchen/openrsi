"""Construct extremizing signed-Pauli orbits in both directions."""
import check


def inverse_step(v):
    """Undo R, then undo the layer of all CZ gates."""
    return check.cz({j: (z, x ^ z) for j, (x, z) in v.items()})


def run(origin, radius):
    states = {0: {origin: (0, 1)}}
    for j in range(1, radius + 1):
        states[j] = check.f(states[j-1])
        states[-j] = inverse_step(states[1-j])
    orbit = {j: check.even_cz(v) for j, v in states.items()}
    for j, v in orbit.items():
        assert check.width(v) == max(1, 2 * abs(j))
        if j+2 in orbit:
            assert check.brickwork(v) == orbit[j+2]
    keys = {j: check.canonical(v) for j, v in orbit.items()}
    for length in range(1, 2*radius+2):
        m = length // 2
        times = range(-m, m+1, 2)
        assert len({keys[j] for j in times}) == m+1
        assert max(check.width(orbit[j]) for j in times) <= length
    print(f'origin={origin} signed exponents={-radius}..{radius} cutoffs=1..{2*radius+1} PASS')


if __name__ == '__main__':
    for origin in (0, 1):
        run(origin, 256)
    print('Witnesses attain separation floor(L/2) and run length floor(L/2)+1.')
