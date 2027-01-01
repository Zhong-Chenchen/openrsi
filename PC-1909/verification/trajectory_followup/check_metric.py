"""Sanity checks for the frozen two-cycle metric and index conventions."""
from analyze import first_window, volume_signature

constant = [100.0] * 220
alternating = [100.0 if i % 2 else 102.0 for i in range(220)]
linear = [100.0 + 0.05*i for i in range(220)]
period_three = [100.0 + (i % 3) for i in range(220)]
assert volume_signature(constant)[1] is None
assert volume_signature(constant)[2] is False
assert volume_signature(alternating)[2] is True
assert volume_signature(alternating)[1] == 0
assert first_window(alternating) == (1,100)
assert volume_signature(linear)[2] is False
assert volume_signature(period_three)[2] is False
delayed = [100.0]*120 + alternating[:100]
window = first_window(delayed)
assert window is not None and 100 < window[1] <= 220
print('Synthetic metric checks PASS: constant, period-2, linear, period-3, delayed period-2.')
print('Delayed first detected window:', window)

if __name__ == '__main__':
    pass
