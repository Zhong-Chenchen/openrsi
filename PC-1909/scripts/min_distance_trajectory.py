import itertools
import json
import math
import sys


def matvec(matrix, vector):
    return [sum(matrix[row][col] * vector[col] for col in range(3))
            for row in range(3)]


def distance(a, b):
    return math.sqrt(sum((a[i] - b[i]) ** 2 for i in range(3)))


def minimum_distance(structure):
    matrix = structure['lattice']['matrix']
    positions = [matvec(matrix, site['abc']) for site in structure['sites']]
    shifts = list(itertools.product((-1, 0, 1), repeat=3))
    translations = [matvec(matrix, shift) for shift in shifts]
    best = float('inf')
    for i, first in enumerate(positions):
        for j, second in enumerate(positions):
            if i == j:
                continue
            for translation in translations:
                candidate = distance(first, [second[k] + translation[k]
                                             for k in range(3)])
                best = min(best, candidate)
    return best


for filename in sys.argv[1:]:
    data = json.load(open(filename))
    distances = [minimum_distance(structure) for structure in data['structure']]
    print(filename, 'sites', len(data['structure'][0]['sites']),
          'steps', len(distances), 'first', distances[0],
          'last', distances[-1], 'min', min(distances), 'max', max(distances))
    print('first five', distances[:5])
    print('last five', distances[-5:])
