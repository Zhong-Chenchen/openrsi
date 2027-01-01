import json
import math
import sys

for filename in sys.argv[1:]:
    data = json.load(open(filename))
    max_force = [max(math.sqrt(sum(x * x for x in force)) for force in step)
                 for step in data['forces']]
    max_stress = [max(abs(x) for row in step for x in row)
                  for step in data['stress']]
    energy = data['e_fr_energy']
    volume = [s['lattice']['volume'] for s in data['structure']]
    print(filename, 'sites', len(data['structure'][0]['sites']),
          'steps', len(max_force))
    print('energy', energy[0], energy[-1], min(energy), max(energy))
    print('volume', volume[0], volume[-1], min(volume), max(volume))
    print('force', max_force[0], max_force[-1], min(max_force), max(max_force))
    print('stress', max_stress[0], max_stress[-1], min(max_stress), max(max_stress))
    for index in list(range(min(5, len(max_force)))) + list(range(max(0, len(max_force) - 5), len(max_force))):
        print(index, max_force[index], max_stress[index], energy[index], volume[index])
