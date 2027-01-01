#!/usr/bin/env python3
"""Check numerical results from a fresh run against pinned targets."""
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def read(relative):
    return json.loads((ROOT / relative).read_text())

def close(actual, expected, tolerance=1e-9):
    assert math.isclose(actual, expected, rel_tol=tolerance, abs_tol=tolerance), (actual, expected)

def main():
    base = read('verification/work/baseline.json')
    fig = read('verification/work/figure.json')
    sens = read('verification/work/selection.json')
    rank = read('verification/work/solar-rank.json')['results']
    threshold = read('verification/work/solar-threshold.json')['results']
    reference_rank = read('submission/solar-rank.json')['results']
    reference_threshold = read('submission/solar-threshold.json')['results']
    cat = read('goes/results/catalogue_analysis.json')
    inj = read('goes/results/calibrated_summary.json')
    pairs = read('goes/results/pair_comparisons.json')['pair_comparisons']
    assert base['n_events_total'] == 18 and base['events_without_qpp_reported'] == [11]
    close(base['band_summaries']['8-11']['p1_mean_depth_percent'], 4.871875)
    close(base['band_summaries']['8-11']['p1_median_depth_percent'], 2.355)
    assert fig['tex_table_crosscheck']['n_component_rows_compared'] == 79
    assert fig['tex_table_crosscheck']['event_metadata_and_all_values_match']
    assert fig['figures']['mean']['n_extra_paths_unmatched_to_table_p1'] == 3
    assert fig['figures']['median']['n_extra_paths_unmatched_to_table_p1'] == 0
    close(fig['figures']['mean']['summary_from_paths_percent'][0], 4.549444444444444)
    close(fig['figures']['median']['summary_from_paths_percent'][0], 2.355)
    assert sens['goes_m_class_groups'] == {'low_M_less_than_5':8, 'high_M_at_least_5':8}
    close(sens['bounds']['2.0']['geometric_depth_ratio_interval'][0], 0.22952309358915737)
    close(sens['bounds']['2.0']['geometric_depth_ratio_interval'][1], 0.5221180344295295)
    close(sens['smallest_gamma_allowing_nonnegative_contrast'], 7.949915601355088)
    assert set(rank) == set(reference_rank) and set(threshold) == set(reference_threshold)
    for key, record in rank.items():
        ref = reference_rank[key]
        assert record['n'] == ref['n'] and record['missing'] == ref['missing']
        for gamma in ('1','3/2','2','3'):
            for direction in ('minimum','maximum'):
                assert record[gamma][direction]['tau_a'] == ref[gamma][direction]['tau_a']
    for key, record in threshold.items():
        ref = reference_threshold[key]
        assert record['maximum_at_two'] == ref['maximum_at_two']
        assert record['first_nonnegative']['polynomial_in_gamma_minus_one'] == ref['first_nonnegative']['polynomial_in_gamma_minus_one']
        assert record['first_nonnegative']['bracket'] == ref['first_nonnegative']['bracket']
    for band, n, upper, tip, coeff in [
        ('8-11',18,'-1/19',2.3720207663810817,[18,3,-38]),
        ('11-14',18,'-13/293',2.319670748434179,[15,9,-38]),
        ('8-11',17,'-29/269',2.737862036731614,[13,1,-41]),
        ('11-14',17,'-20/247',2.5705625319186325,[15,0,-37]),
    ]:
        sample = 'all_listed' if n == 18 else 'any_P1'
        assert rank[f'modulation_depth_percent/{band}/{sample}']['2']['maximum']['tau_a'] == upper
        t = threshold[f'{band}/{n}']
        assert t['maximum_at_two'] == upper
        assert t['first_nonnegative']['polynomial_in_gamma_minus_one'] == coeff
        close(t['first_nonnegative']['gamma'],tip)
    for band, upper in zip(('8-11','11-14','14-17','17-20'),('-6/37','-5/74','-4/33','-13/37')):
        assert rank[f'modulation_depth_percent/{band}/same_flares']['2']['maximum']['tau_a'] == upper
    for band in ('8-11','11-14'):
        assert rank[f'modulation_depth_percent/{band}/all_listed']['3']['maximum']['decimal'] > 0
    assert cat['n'] == 723 and cat['labels'] == {'Yes':235, 'No':488}
    close(cat['detected_only_correlations']['spearman_period_duration'], 0.7346403814607747)
    close(cat['logistic']['coefficients']['per_decade_class_flux']['odds_ratio'], 2.199528023384022, 1e-6)
    assert inj['selected_events'] == 14 and inj['n_detector_settings'] == 72 and not inj['failures']
    assert inj['model_conditional_heldout_hits'] == 845
    assert inj['model_conditional_heldout_trials'] == 73728
    for period, n, ratio in [(16,6,3.),(32,9,2.),(64,4,2.)]:
        record = pairs[f'{period}s_400s_over_full_no_detrend']
        assert record['n'] == n
        close(record['median_ratio'], ratio)
    assert pairs['64s_30s_over_raw_full']['n'] == 10
    close(pairs['64s_30s_over_raw_full']['median_ratio'], 3.)
    with (ROOT/'goes/results/calibrated_injections.csv').open(newline='') as f:
        assert sum(1 for _ in csv.DictReader(f)) == 216
    print('PASS: HEL1OS table, 79 TeX rows, plotted paths and selection bounds')
    print('PASS: exact rank completions, gamma=2 extrema and independent tipping thresholds')
    print('PASS: AFINO selected sample and GOES measured-background diagnostics')
    print('PASS: pinned numerical targets match the fresh independent replay')

if __name__ == '__main__':
    main()
