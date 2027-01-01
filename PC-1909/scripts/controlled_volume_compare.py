from fractions import Fraction

rows = [
    ('Li1Si1_02', 5000, 320.0, 4999, 4853, 93, 0, 24, 29),
    ('Li1Si1_03', 3000, 400.0, 2998, 2875, 77, 0, 19, 27),
    ('Li1Si1_04', 2000, 560.0, 2000, 1912, 60, 0, 14, 14),
]
print('composition,initial_trials,target_volume_A3,completed,converged,ionic_right_censored,electronic_false,malformed_partial,job_error,all_failure_count,all_failure_rate')
for name, initial, volume, completed, conv, ionic, electronic, malformed, job in rows:
    failures = initial - conv
    print(name, initial, volume, completed, conv, ionic, electronic, malformed, job, failures, failures / initial, sep=',')
print('volume_ratio_560_to_320', Fraction(560, 320), float(Fraction(560, 320)))
print('failure_rate_ratio_560_to_320', (88 / 2000) / (147 / 5000))
