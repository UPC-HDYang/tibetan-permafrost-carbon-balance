"""Check selected published-table calculations with the Python standard library."""

import csv
import hashlib
import json
import math
from pathlib import Path
from statistics import mean


ROOT = Path(__file__).resolve().parent


def table_file(number):
    path, = ROOT.glob(f'Table_S{number}_*')
    return path


def rows(number):
    with table_file(number).open(newline='', encoding='utf-8-sig') as stream:
        return list(csv.DictReader(stream))


def summary(number):
    return json.loads(table_file(number).read_text(encoding='utf-8'))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def close(actual, expected, tolerance, label):
    check(math.isclose(float(actual), float(expected), abs_tol=tolerance, rel_tol=0),
          f'{label}: {actual} differs from {expected}')


def verify_files():
    for line in (ROOT / 'SHA256SUMS').read_text().splitlines():
        expected, name = line.split('  ', 1)
        check(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected,
              f'File checksum mismatch: {name}')


def annual_budget():
    data = rows(4)
    check([int(r['year']) for r in data] == list(range(2001, 2026)), 'Table S4 year coverage')
    for r in data:
        nee = float(r['NEE_E0_anchored_TgC'])
        close(float(r['Reco_E0_anchored_TgC']) - float(r['GPP_E0_anchored_TgC']),
              nee, .00151, f"Carbon balance in {r['year']}")
        close(nee + float(r['Fire_GFED_TgC']) + float(r['RTS_Thaw_TgC']),
              r['Total_E0_Budget_TgC'], .00111, f"Disturbance-adjusted budget in {r['year']}")
    value = mean(float(r['Total_E0_Budget_TgC']) for r in data)
    close(value, summary(9)['headline_E0_primary_2001_2025']['Total_Budget_TgC_yr'], .0051, '2001–2025 mean')
    print(f'Plateau budget across {len(data)} years: {value:.2f} Tg C/yr')
    annual = rows(15)
    check([r['year'] for r in annual] == [r['year'] for r in data], 'Table S15 year coverage')
    primary, = (r for r in rows(19) if r['product'] == 'Primary_E0_Anchored')
    for column, published in [('East', 'east_budget_TgC_yr'), ('West', 'west_budget_TgC_yr')]:
        regional = mean(float(r[f'{column}_Primary_TgC']) for r in annual)
        print(f'{column} NEE: S15 annual mean {regional:+.3f}; S19 primary row {float(primary[published]):+.2f} Tg C/yr')


def model_comparisons():
    full = summary(27)
    variants = rows(25)
    overview = full['phase0_multiverse']
    check(len(variants) == overview['n_specs'] == 50, 'Table S25 specification count')
    columns = ['c1_east_sink_both_families', 'c2_west_gt_east',
               'c3_west_rf_gbdt_disagree_or_uncertain', 'c4_total_in_bound']
    for idx, column in enumerate(columns, 1):
        flags = [r[column] for r in variants]
        check(set(flags) <= {'True', 'False'}, f'Invalid flag: {column}')
        passed = flags.count('True')
        close(100 * passed / len(variants), overview[f'c{idx}_survival_pct'], .001, column)
        print(f'C{idx}: {passed}/{len(variants)} specifications meet the recorded criterion')
    for column, key in [('east_Tg', 'east_Tg_range'), ('west_Tg', 'west_Tg_range'),
                        ('total_Tg', 'total_Tg_range'), ('west_minus_east_gCm2yr', 'contrast_gCm2yr_range')]:
        values = [float(r[column]) for r in variants]
        for endpoint, stored in zip((min(values), max(values)), overview[key]):
            close(endpoint, stored, .01, key)
    folds = {r['label']: r for r in full['phase1_leave_region_out']}
    slim = rows(24)
    check(len(slim) == len(folds) == 8 and {r['fold'] for r in slim} == set(folds), 'Table S24 fold coverage')
    for r in slim:
        result = folds[r['fold']]
        close(r['east_Tg'], result['zones']['East_ge94E']['mean_Tg'], .0051, r['fold'])
        close(r['we_contrast_gCm2yr'], result['west_minus_east']['en_gCm2yr'], .0051, r['fold'])
    independent = [r for r in rows(19) if r['independence_class'] in ('Independent_ESM', 'Independent_Inversion')]
    positive = sum(float(r['west_minus_east_gCm2yr']) > 0 for r in independent)
    check(len(independent) == full['phase3_product_independence_audit']['n_classB_zero_qtp_towers'], 'Independent product count')
    print(f'Positive west-minus-east intensity contrast: {positive}/{len(independent)} inversion and Earth system model streams')


def detection_and_warming():
    trials = rows(26)
    for r in trials:
        tp, fn, fp, tn = (int(r[key]) for key in ('tp', 'fn', 'fp', 'tn'))
        label = f"{r['placement']} {r['regime']} {r['k_towers']}"
        for n, d, field in [(tp, tp+fn, 'source_recall_pct'), (fn, tp+fn, 'fnr_pct'), (fp, fp+tn, 'fpr_pct')]:
            close(100*n/d, r[field], .051, label+' '+field)
    scenarios = rows(28)
    records = {(item['pathway'], float(item['dT_C'])): item for item in summary(29)['scenarios']}
    keys = [(row['pathway'], float(row['dT_C'])) for row in scenarios]
    check(len(keys) == len(records) == len(set(keys)) == 31 and set(keys) == set(records), 'Warming scenario coverage')
    for key, r in zip(keys, scenarios):
        other = records[key]
        check(set(r) == set(other), f'Scenario schema: {key}')
        for field, value in r.items():
            if field == 'pathway':
                continue
            if value == '':
                check(other[field] is None, f'Unavailable result {key} {field}')
            else:
                close(value, other[field], 1e-8, f'{key} {field}')
    print(f'Checked confusion rates for {len(trials)} injection trials and all fields for {len(scenarios)} warming cases')


if __name__ == '__main__':
    verify_files()
    annual_budget()
    model_comparisons()
    detection_and_warming()
