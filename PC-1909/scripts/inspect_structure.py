import json

for fn in ['sources/raw/01_200167.json', 'sources/raw/01_400129.json',
           'sources/raw/01_700337.json']:
    data = json.load(open(fn))
    structure = data['structure'][0]
    print()
    print(fn, structure.keys())
    print('n sites', len(structure['sites']))
    print('site keys', structure['sites'][0].keys())
    print('lattice', structure['lattice'])
    print('first site', structure['sites'][0])
