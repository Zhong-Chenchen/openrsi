import json
import math


def trajectory_stats(path):
    data = json.load(open(path))
    n = len(data['forces'])
    max_force = [
        max(math.sqrt(sum(x * x for x in force)) for force in step)
        for step in data['forces']
    ]
    max_stress = [
        max(abs(x) for row in step for x in row)
        for step in data['stress']
    ]
    energy = data['e_fr_energy']
    volume = [float(s['lattice']['volume']) for s in data['structure']]
    print()
    print(path, 'steps', n, 'sites', len(data['structure'][0]['sites']))
    print('energy first,last,min', energy[0], energy[-1], min(energy))
    print('volume first,last,min,max', volume[0], volume[-1], min(volume), max(volume))
    print('max_force first,last,min,max', max_force[0], max_force[-1], min(max_force), max(max_force))
    print('max_stress first,last,min,max', max_stress[0], max_stress[-1], min(max_stress), max(max_stress))
    print('first five force/stress/energy/volume')
    for i in range(min(5, n)):
        print(i, max_force[i], max_stress[i], energy[i], volume[i])
    if n > 5:
        print('last five force/stress/energy/volume')
        for i in range(max(0, n - 5), n):
            print(i, max_force[i], max_stress[i], energy[i], volume[i])


for filename in [
    'sources/raw/01_200167.json',
    'sources/raw/01_400129.json',
    'sources/raw/01_700337.json',
]:
    trajectory_stats(filename)
