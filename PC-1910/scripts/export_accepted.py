"""Add a final-prediction export to the exact public #13890 training script."""
from hashlib import sha256
from pathlib import Path
import sys

source = Path(sys.argv[1]).read_bytes()
assert sha256(source).hexdigest() == '4923e343eeeaded84ed7c75c9b13d0670c35a08b1be10c37544df1f688df9d2d'
anchor = '        gr=defaultdict(list)\n'
assert source.decode().count(anchor) == 1
capture = '''        with t0.no_grad():
            prediction = np.concatenate([net(*b).numpy() for _, b in batches(ev, 128)])[len(dev):]
        np.testing.assert_array_equal(abs(prediction-y[te].numpy()),e[len(dev):])
        output = Path('accepted-' + str(n) + '.csv')
        with output.open('x') as stream:
            print("row,sites,poor,forecast", file=stream)
            for i, count, share, value in zip(te, N, p, prediction):
                print(i, count, round(count*share), float(value), sep=',', file=stream)
'''
with Path(sys.argv[2]).open('x') as out:
    out.write(source.decode().replace(anchor, capture + anchor))
