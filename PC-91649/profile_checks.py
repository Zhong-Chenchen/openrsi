#!/usr/bin/env python3
"""Exact local obstruction and an exact longest-filtration example."""

from itertools import product

import numpy as np
import sympy as sp


def edge(size, first, second):
    matrix = sp.zeros(size)
    matrix[first, second] = 1
    matrix[second, first] = 1
    return matrix


def filtration(matrices, initial):
    basis = sp.Matrix(initial)
    dimensions = [basis.rank()]
    while dimensions[-1] < basis.rows:
        expanded = sp.Matrix.hstack(basis, *(matrix * basis for matrix in matrices))
        basis = sp.Matrix.hstack(*expanded.columnspace())
        dimensions.append(basis.cols)
        if dimensions[-1] == dimensions[-2]:
            break
    return dimensions


def commutant_dimension(matrices):
    size = matrices[0].rows
    columns = []
    for row in range(size):
        for column in range(size):
            unit = sp.zeros(size)
            unit[row, column] = 1
            entries = []
            for matrix in matrices:
                entries.extend(unit * matrix - matrix * unit)
            columns.append(sp.Matrix(entries))
    equations = sp.Matrix.hstack(*columns)
    return size * size - equations.rank()


def numerical_filtration(matrices, initial, tolerance=1e-9):
    basis = initial.reshape(-1, 1)
    dimensions = [1]
    while dimensions[-1] < len(initial):
        candidate = np.concatenate([basis] + [h @ basis for h in matrices], axis=1)
        left, singular_values, _ = np.linalg.svd(candidate, full_matrices=False)
        rank = int(np.count_nonzero(singular_values > tolerance))
        basis = left[:, :rank]
        dimensions.append(rank)
        if dimensions[-1] == dimensions[-2]:
            break
    return dimensions


def first_nonreal_trace(matrices, maximum_length):
    size = matrices[0].rows
    for length in range(1, maximum_length + 1):
        for indices in product(range(len(matrices)), repeat=length):
            value = sp.eye(size)
            for index in indices:
                value = value * matrices[index]
            trace = sp.expand(sp.trace(value))
            if sp.im(trace) != 0:
                return indices, trace
    return None


def main():
    size = 7
    identity = sp.eye(size)
    diagonal = sp.diag(*range(size))
    path = sp.zeros(size)
    for index in range(size - 1):
        path += edge(size, index, index + 1)

    branch = edge(size, 0, 2)
    root = identity[:, 0]
    layers = filtration([diagonal, path, branch], root)
    assert layers == [1, 3, 4, 5, 6, 7]
    assert commutant_dimension([diagonal, path, branch]) == 1
    print('REAL LONGEST-PROFILE EXAMPLE')
    print('T = diag(0,1,2,3,4,5,6), X = path adjacency, Y = edge(0,2)')
    print('exact filtration dimensions from eigenvector e_0:', layers)
    print('exact commutant dimension:', 1)

    parameter = sp.symbols('t')
    entries = [sp.Integer(1), parameter]
    for index in range(1, size - 1):
        entries.append(sp.expand((parameter - index) * entries[index] - entries[index - 1]))
    eigenvector = sp.Matrix(entries)
    characteristic = sp.expand((parameter - (size - 1)) * entries[-1] - entries[-2])
    word_vectors = [eigenvector, path * eigenvector, branch * eigenvector,
                    diagonal * path * eigenvector, diagonal * branch * eigenvector,
                    path * path * eigenvector, path * branch * eigenvector]
    determinant = sp.Matrix.hstack(*word_vectors).det(method='domain-ge')
    remainder = sp.factor(sp.rem(determinant, characteristic, parameter))
    assert sp.gcd(characteristic, determinant) == 1
    assert sp.gcd(characteristic, sp.diff(characteristic, parameter)) == 1
    print('exact characteristic polynomial of T+X:', sp.factor(characteristic))
    print('exact minor modulo characteristic polynomial:', remainder)
    print('gcd(characteristic, minor) = 1; every eigenvector has profile [1,3,7]')

    matrices = [np.array(matrix.tolist(), dtype=float) for matrix in
                [diagonal, path, branch]]
    eigenvalues, eigenvectors = np.linalg.eigh(matrices[0] + matrices[1])
    print('eigenvalues of T+X:', np.round(eigenvalues, 8).tolist())
    print('floating-point confirmation at tolerance 1e-9:')
    for index in range(size):
        print(index, numerical_filtration(matrices, eigenvectors[:, index]))

    core_tail_projection = sp.diag(0, 0, 0, 0, 1, 1, 0)
    imaginary_link = sp.zeros(size)
    imaginary_link[4, 5] = sp.I
    imaginary_link[5, 4] = -sp.I
    rank_one_input = core_tail_projection + imaginary_link
    assert rank_one_input.rank() == 1
    local = [core_tail_projection, path, rank_one_input]
    centralizer = commutant_dimension(local)
    assert centralizer == 1
    assert core_tail_projection ** 2 == core_tail_projection
    assert core_tail_projection.rank() == 2
    assert core_tail_projection[5:7, 5:7].rank() == 1
    print('\nIRREDUCIBLE LOCAL COUNTEREXAMPLE TO PROJECTION-ONLY ARGUMENT')
    print('C = diag(0,0,0,0,1,1,0), X = path adjacency')
    print('Y = C + i(E_45-E_54) has rank one, with P=span(e_0,...,e_4)')
    print('dim commutant =', centralizer)
    print('rank C = 2, rank of tail compression = 1')
    print('z(C), z(X), z(Y) = 0, 1, i')
    print('all pairs are realifiable: C,X are real; Y has rank one')
    polynomial = path.charpoly().as_expr()
    variable = next(iter(polynomial.free_symbols))
    print('X has simple spectrum:', sp.gcd(polynomial, sp.diff(polynomial, variable)) == 1)
    witness = first_nonreal_trace(local, maximum_length=9)
    assert witness is not None
    indices, trace = witness
    labels = ''.join('CXY'[index] for index in indices)
    assert labels == 'CXXXXYX' and trace == sp.I
    print('first nonreal trace in all words through that length:', labels, '=', trace)
    print('This local example does not satisfy the short-trace hypothesis.')


if __name__ == '__main__':
    main()
