import glob
import json

for fn in glob.glob('sources/raw/01_*.json'):
    print()
    print('FILE', fn)
    data = json.load(open(fn))
    print(type(data), list(data) if isinstance(data, dict) else len(data))
    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, (list, dict)):
                print(key, 'type', type(value).__name__, 'len', len(value),
                      'sample', repr(value)[:300])
            else:
                print(key, repr(value)[:300])
