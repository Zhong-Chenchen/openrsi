"""Enumerate unordered closed words for every n >= 16 using integer labels."""

from collections import Counter
from datetime import datetime, timezone
from itertools import combinations_with_replacement


# A label (b_x, b_y, d, t, r) has wavevector (n*b_x+d, n*b_y)
# and phase exp(i*(t*theta+r*psi)). Lowercase d,t,r denote primed modes.
letters = {
    'e': (0, 0, 1, 0, 0),
    'D': (1, 1, 0, 0, 0),
    'd': (1, 1, 1, 0, 0),
    'T': (0, 1, 0, 0, 0),
    't': (0, -2, 2, 1, 0),
    'R': (2, -1, 0, 0, 0),
    'r': (-6, 3, 1, 0, 1),
}
letters.update({'-' + k: tuple(-a for a in v) for k, v in letters.items()})


def main():
    print(datetime.now(timezone.utc))
    for size in range(1, 6):
        closed = Counter()
        twisted = []
        for word in combinations_with_replacement(letters, size):
            i, j, offset, theta, psi = map(sum, zip(*(letters[k] for k in word)))
            # No nonzero leading vector can be canceled by this offset.
            assert abs(offset) < 16
            if (i, j, offset) == (0, 0, 0):
                closed[theta, psi] += 1
                if theta or psi:
                    twisted.append(word)
        print(size, dict(closed), twisted)
        assert closed[0, 0] == [0, 7, 2, 28, 14][size - 1]
        if size < 5:
            assert not twisted
        else:
            assert set(twisted) == {
                ('e', 'e', '-T', '-T', '-t'),
                ('e', '-R', '-R', '-R', '-r'),
                ('T', 'T', 't', '-e', '-e'),
                ('R', 'R', 'R', 'r', '-e'),
            }


if __name__ == '__main__':
    main()
