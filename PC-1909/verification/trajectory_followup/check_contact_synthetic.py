"""Test periodic-contact handling for simple and skew cells."""
from silica_explore import any_short_contact

def structure(matrix,coords):
    return {'lattice':{'matrix':matrix},'sites':[{'abc':p} for p in coords]}

cubic=[[10.0,0,0],[0,10.0,0],[0,0,10.0]]
assert any_short_contact(structure(cubic,[[0,0,0],[0.05,0,0]])) is True
assert any_short_contact(structure(cubic,[[0,0,0],[0.95,0,0]])) is True
assert any_short_contact(structure(cubic,[[0,0,0],[0.1,0,0]])) is False
assert any_short_contact(structure(cubic,[[0,0,0],[0.075,0,0]])) is False
skew=[[10.0,0,0],[9.8,0.5,0],[0,0,10.0]]
assert any_short_contact(structure(skew,[[0,0,0],[0.5,0.5,0]])) is True
singular=[[1,0,0],[0,1,0],[0,0,0]]
assert any_short_contact(structure(singular,[[0,0,0],[0.5,0.5,0]])) is None
print('Synthetic periodic-contact checks PASS: near, wrapped, far, strict boundary, skew, singular.')
