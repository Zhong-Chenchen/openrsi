# Exact difference audit failure records

- 2027-01-01T23:24Z: first run of submission/exact_difference_decimal.py reached the output stage but failed with TypeError: Object of type Fraction is not JSON serializable because the integer difference matrix D was still represented as Fraction objects. Fixed by serializing D entries as integers; no numerical inputs changed.
- 2027-01-01T23:24Z: first sensitivity-grid run failed with ValueError: inverse requires square matrix because the old-contrast covariance slice used all six columns (S[:5][:]) instead of the 5x5 block. Fixed to S[:5][:5]; exact baseline and sensitivity results were then regenerated.
