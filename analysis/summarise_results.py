"""Write results/SUMMARY.md: every headline number, read from the results files.

Nothing in the summary is typed by hand, so the table cannot drift from the results.
A result that has not been produced yet is reported as "not run".

Usage:  python analysis/summarise_results.py
Needs:  results/*.json
Writes: results/SUMMARY.md
"""
import json
from pathlib import Path

import numpy as np

R = Path('results')
FRAME = "field's frame"
PLATE, SQUARES = "plate's DMSO mean removed", "control: field's frame, squares added"


def load(name):
    p = R / name
    return json.load(open(p)) if p.exists() else None


def pval(p, perms):
    """A permutation test cannot report a p-value below one over the number of permutations."""
    return f'< {1 / perms:.3f}' if p == 0 else f'{p:.3f}'


def pct(x, digits=1):
    return f'{100 * x:.{digits}f}%'


def lab_name(s):
    return 'lab ' + s.split('_')[1]


def e1_section():
    """e1: control wells name the lab. Markdown lines, none if the result is not there yet."""
    lines = []
    e1 = load('e1.json')
    if e1:
        a, b = e1['all_sources'], e1['without_1536_well_sources']
        cm = np.array(a['confusion_matrix']['rows_true_cols_pred'])
        lines += ['## e1: control wells name the lab', '',
                  '| | |', '|---|---|',
                  f"| wells, plates, labs | {a['n_wells']:,}, {a['n_plates']:,}, {a['n_labs']} |",
                  f"| features | {a['n_features']:,} |",
                  f"| balanced accuracy, plates held out | {pct(a['balanced_accuracy'], 2)} |",
                  f"| chance | {pct(a['chance'])} |",
                  f"| wells named wrongly | {int(cm.sum() - np.trace(cm))} |",
                  f"| without the 1536-well labs ({b['n_labs']} labs) | {pct(b['balanced_accuracy'], 2)} |", '']
    return lines


def e1_redteam_section():
    """e1 red team: each row changes one thing about the baseline. Markdown lines, "not run" if the result is not there yet."""
    lines = []
    rt = load('e1-redteam.json')
    lines += ['## e1 red team', '']
    if rt:
        lines += [f"At most {rt['settings']['wells_per_plate']} wells per plate. Each row changes one thing about the baseline.", '',
                  '| test | balanced accuracy | chance | wells | features |', '|---|---|---|---|---|']
        for name, r in rt['tests'].items():
            lines.append(f"| {name} | {pct(r['balanced_accuracy'], 2)} | {pct(r['chance'])} | {r['n_wells']:,} | {r['n_features']:,} |")
        one = rt['single_features']['one_feature_classifier']
        lines += ['', 'Best single features, one at a time: ' + '; '.join(f'`{k}` {pct(v)}' for k, v in one.items()) + '.', '']
    else:
        lines += ['not run', '']
    return lines


def e2_section():
    """e2: where plate 1053600681 sits. Markdown lines, none if the result is not there yet."""
    lines = []
    vote = load('e1-vote-1053600681.json'); pos = load('e2-plate-position-1053600681.json')
    if vote and pos:
        t = vote['target']
        others = {k: v for k, v in pos['distance_to_each_lab'].items() if k != pos['lab']}
        lines += ['## e2: plate 1053600681', '', '| | |', '|---|---|',
                  f"| wells named as its own lab | {t['wells_named_own_lab']} of {t['n_wells']} |",
                  f"| distance to its own lab's centre | {pos['distance_to_own_lab']} within-plate spreads |",
                  f"| percentile of that among the lab's {pos['own_lab_plates']} plates | {pos['percentile_among_own_lab_plates']} |",
                  f"| distance to the other labs' centres | {min(others.values())} to {max(others.values())} |",
                  f"| plates anywhere nearer another lab's centre than their own | {pos['displaced_plates']['n']} of {pos['n_plates']:,} |", '']
    return lines


def e1b_section():
    """e1b: distance between two plates of one lab, by time apart. Markdown lines, none if the result is not there yet."""
    lines = []
    dr = load('e1b-drift-source_2.json')
    if dr:
        lines += ['## e1b: distance between two plates of one lab, by time apart', '',
                  f"{dr['lab']}, {dr['n_plates']} plates, {dr['n_batches']} batches, {dr['first_batch']} to {dr['last_batch']}.", '',
                  '| time between batches | pairs | median distance | ratio to same batch |', '|---|---|---|---|']
        lines += [f"| {b['gap']} | {b['n_pairs']:,} | {b['median']} | {b['ratio_to_same_batch']} |" for b in dr['bins']]
        lines.append('')
    return lines


def cell_count_section():
    """Cell count of plate 1053600681. Markdown lines, none if the result is not there yet."""
    lines = []
    cc = load('cell-count-1053600681.json')
    if cc:
        lines += ['## Cell count: plate 1053600681', '',
                  f"{cc['cells_per_well']} cells per untreated well. Percentile {cc['same_batch']['percentile']} of "
                  f"{cc['same_batch']['n_plates']} plates in its batch, {cc['whole_lab']['percentile']} of "
                  f"{cc['whole_lab']['n_plates']} in its lab.", '']
    return lines


def e8_section():
    """e8: same drug, different answer. Markdown lines, none if the result is not there yet."""
    lines = []
    e8 = load('e8-redteam.json')
    if e8:
        c = e8['all_features']; p = c['pooled_within_lab_and_compound']
        lines += ['## e8: same drug, different answer', '',
                  f"{e8['n_plates']} plates, {e8['n_labs']} labs, {e8['n_wells']:,} wells. Each plate is compared with every lab but its own.", '',
                  '| compound | agreement with own lab | with other labs | inside labs: Spearman (p) | between labs: Spearman (p) | effect size, CV of lab means | CV inside a lab |',
                  '|---|---|---|---|---|---|---|']
        for name, v in c['compounds'].items():
            lines.append(f"| {name} | {v['agreement_with_own_lab']} | {v['agreement_with_other_labs']} | "
                         f"{v['within_labs']['spearman']} ({pval(v['within_labs']['p_permutation'], e8['settings']['perms'])}) | "
                         f"{v['between_labs']['spearman']} ({v['between_labs']['p']:.2f}) | "
                         f"{v['effect_size']['cv_of_lab_means_pct']}% | {v['effect_size']['median_cv_within_lab_pct']}% |")
        lines += ['', f"Pooled inside lab and compound: Spearman {p['spearman']}, shuffled {p['null_mean']} "
                      f"(95th percentile {p['null_95pct']}), permutation p {pval(p['p_permutation'], e8['settings']['perms'])}.", '']
    return lines


def e9_section():
    """e9: the certificate, replayed. Markdown lines, none if the result is not there yet."""
    lines = []
    rp = load('e9-replay.json')
    if rp:
        n = sum(v['n_batches'] for v in rp['labs'].values()); out = sum(v['batches_outside'] for v in rp['labs'].values())
        lines += ['## e9: the certificate, replayed', '',
                  f"Rule: {rp['rule']}. Each lab is scaled on every other lab; z-scores clipped to +-{rp['z_clip']:.0f}.",
                  f"{out} of {n} batches are outside, in {sum(v['batches_outside'] > 0 for v in rp['labs'].values())} of {len(rp['labs'])} labs.", '',
                  '| lab | batches | plates | verdicts in run order (. in distribution, O outside) |', '|---|---|---|---|']
        lines += [f"| {lab_name(k)} | {v['n_batches']} | {v['n_plates']} | `{''.join('O' if b['verdict'] == 'outside' else '.' for b in v['batches'])}` |"
                  for k, v in sorted(rp['labs'].items(), key=lambda kv: int(kv[0].split('_')[1]))]
        lines.append('')
        for lab in [k for k, v in rp['labs'].items() if v['batches_outside']]:
            lines += [f'### {lab_name(lab)}', '',
                      '| run | date | batch | plates | cells per well | vs own history | from baseline | to nearest other | nearest | plates outside | verdict | drift percentile |',
                      '|---|---|---|---|---|---|---|---|---|---|---|---|']
            lines += [f"| {b['run']} | {b['date'] or ''} | {b['batch']} | {b['n_plates']} | {b['cells_per_well']:.0f} | {b['cell_count_vs_own_history'] or ''} | "
                      f"{b['from_baseline']} | {b['to_nearest_other']} | {lab_name(b['nearest_other'])} | {b['plates_outside']} | {b['verdict']} | {b['drift_percentile_in_field']} |"
                      for b in rp['labs'][lab]['batches']]
            lines.append('')
    return lines


def e9_redteam_section():
    """e9 red team. Markdown lines, none if the result is not there yet."""
    lines = []
    rr = load('e9-replay-redteam.json')
    if rr:
        lines += ['## e9 red team', '', '| lab | variant | verdicts | features |', '|---|---|---|---|']
        lines += [f"| {lab_name(lab)} | {name} | `{v['verdicts']}` | {v['n_features']:,} |" for lab, vs in rr.items() for name, v in vs.items()]
        lines.append('')
    return lines


def e6_section():
    """e6: what moved, first flagged batch and last batch. Markdown lines, none if the result is not there yet."""
    lines = []
    for name, title in (('e6-what-moved-source_2-first-flag.json', 'first flagged batch'), ('e6-what-moved-source_2.json', 'last batch')):
        e6 = load(name)
        if e6:
            s = e6['share_of_displacement']
            lines += [f"## e6: what moved, {lab_name(e6['lab'])}, {title} ({e6['date']}, {e6['n_plates']} plates)", '',
                      f"{e6['distance_in_spreads']} spreads from the lab's first batch. Cell-level features carry {pct(s['by_level']['cell'])} of the "
                      f"squared displacement and are {pct(e6['share_of_features']['cell'])} of the features. Shifts in standard deviations of the field.", '',
                      '| channel | measurement | features | mean shift | mean absolute shift | share with the same sign |', '|---|---|---|---|---|---|']
            lines += [f"| {g['channel']} | {g['measurement']} | {g['n_features']} | {g['mean_shift']:+.2f} | {g['mean_abs_shift']:.2f} | {pct(g['share_same_sign'])} |"
                      for g in e6['groups'][:12]]
            lines.append('')
    return lines


def e10_section():
    """e10: does the certificate predict the drug answer? Markdown lines, none if the result is not there yet."""
    lines = []
    e10 = load('e10-certificate-predicts-answer.json')
    if e10:
        row = lambda name, v: (f"| {name} | " + ' | '.join(
            f"{v[k]['spearman']:+.2f} ({v[k]['n_batches']})" if k in v else '' for k in
            ('drift_vs_agreement_with_own_baseline', 'drift_vs_agreement_with_field')) + ' |')
        a = e10['inside_labs']['drift_vs_agreement_with_own_baseline']
        lines += ['## e10: does the certificate predict the drug answer?', '',
                  f"{e10['n_plates']:,} plates, {e10['n_labs']} labs, {e10['n_wells']:,} wells. Compounds pooled: {', '.join(e10['compounds_pooled'])}.",
                  f"Spearman between a batch's drift from its lab's baseline and the agreement of its drug effects, after removing each lab's mean. "
                  f"Null: batches shuffled inside their lab, {e10['permutations']:,} times; for every row below the permutation p is "
                  f"{pval(0, e10['permutations'])} unless stated.", '',
                  '| batches used | with the lab\'s own first batch (n) | with the field (n) |', '|---|---|---|',
                  row('every batch', e10['inside_labs'])]
        lines += [row(k, v) for k, v in e10['sensitivity'].items()]
        lines += ['', f"Shuffled: {a['null_mean']:+.2f}, 5th percentile {a['null_5pct']:+.2f}.", '',
                  '| lab | flagged batches | agreement with own first batch, flagged | unflagged | exact p, one-sided | arrangements |', '|---|---|---|---|---|---|']
        for lab, v in e10['flagged_against_unflagged'].items():
            o = v['with_own_baseline']
            if o:
                lines.append(f"| {lab_name(lab)} | {o['n_flagged']} | {o['flagged']} | {o['unflagged']} | {o['p_exact_one_sided']:.4f} | {o['n_arrangements']} |")
        lines.append('')
    return lines


def e11_section():
    """e11: did the known answer come out? Markdown lines, none if the result is not there yet."""
    lines = []
    e11 = load('e11-known-answer.json')
    if e11:
        lines += ['## e11: did the known answer come out?', '', f"Rule: {e11['rule']}.",
                  f"{len(e11['failed'])} batches failed, {sum(f['n_plates'] for f in e11['failed'])} plates.", '',
                  '| lab | batch | plates | agreement with the field | effect size | lab median effect size |', '|---|---|---|---|---|---|']
        lines += [f"| {lab_name(f['lab'])} | {f['batch']} | {f['n_plates']} | {f['agreement']} | {f['size']} | {f['lab_median_size']} |" for f in e11['failed']]
        lines += ['', 'Whole plates, every well compared with the field\'s effect of ' + e11['probe'][0]['compound'] + ':', '',
                  '| batch | verdict | plate | wells the map says hold it | their agreement with the field | wells anywhere that look like it | what the map says those hold |',
                  '|---|---|---|---|---|---|---|']
        lines += [f"| {p['batch']} | {p['batch_verdict']} | {p['plate']} | {', '.join(p['wells_the_map_says_hold_it'])} | "
                  f"{', '.join(str(v) for v in p['their_agreement_with_the_field'])} | {', '.join(p['wells_that_look_like_it']) or 'none'} | "
                  f"{', '.join(p['what_the_map_says_those_hold']) or ''} |" for p in e11['probe']]
        lines.append('')
    return lines


def e12_section():
    """e12: does the field's frame make labs comparable? Markdown lines, none if the result is not there yet."""
    lines = []
    e12 = load('e12-field-normalization.json')
    if e12:
        E = e12['every_batch']
        names = {'raw': 'as measured', 'own': 'own controls, by feature', 'scaled': 'own controls, by component', 'field': "the field's frame"}
        ways = [m for m in names if m in E['agree_field']]
        lines += ["## e12: does the field's frame make labs comparable?", '',
                  f"{e12['n_plates']:,} plates, {e12['n_labs']} labs, {E['n_batches']} batches; {e12['batches_left_out_for_failed_positive_controls']} batches left out "
                  f"for failed positive controls. {e12['k']} principal components, shrinkage {e12['shrink']}. Compounds: {', '.join(e12['compounds'])}.", '',
                  '| measure | ' + ' | '.join(names[m] for m in ways) + " | batches where the field's frame is higher |", '|---|' + '---|' * (len(ways) + 1)]
        for key, title in (('agree_field', 'agreement with every other lab'), ('margin', 'margin over the wrong compound'),
                           ('matched', 'right compound recognised'), ('agree_own', "agreement with the lab's own first batch")):
            lines.append(f"| {title} | " + ' | '.join(f"{E[key][m]:.3f}" for m in ways) + f" | {E[key]['field_better_in']} |")
        cv = E['effect_size_cv_across_batches_within_lab']
        lines += [f"| spread of effect size between batches of a lab | " + ' | '.join(f"{cv[m]:.3f}" for m in ways) + ' | lower is tighter |', '']
        grid = sorted(R.glob('e12-field-normalization-*.json'))
        if grid:
            lines += ['| components | shrinkage | agreement, as measured | in the frame | higher in | margin higher in |', '|---|---|---|---|---|---|']
            for f in [R / 'e12-field-normalization.json'] + grid:
                g = json.loads(f.read_text()); a = g['every_batch']['agree_field']
                lines.append(f"| {g['k']} | {g['shrink']} | {a['raw']:.3f} | {a['field']:.3f} | {a['field_better_in']} | {g['every_batch']['margin']['field_better_in']} |")
            lines.append('')
    return lines


def e13_section():
    """e13: is a denser baseline a tighter one? Markdown lines, none if the result is not there yet."""
    lines = []
    e13 = load('e13-baseline-density.json')
    if e13:
        lines += ['## e13: is a denser baseline a tighter one?', '',
                  f"{e13['n_plates']:,} plates, {e13['n_labs']} labs, {e13['n_batches']} batches. Distances in within-plate spreads.", '',
                  '| plates in a lab\'s own baseline | distance between two such baselines of one batch | 10th to 90th percentile | batches large enough |', '|---|---|---|---|']
        lines += [f"| {k} | {v['mean']:.2f} | {v['p10']:.2f} to {v['p90']:.2f} | {v['batches_large_enough']} |" for k, v in e13['own_baseline_by_plates'].items()]
        lines += ['', '| labs in the reference | distance between two references that share no lab | 10th to 90th percentile |', '|---|---|---|']
        lines += [f"| {k} | {v['mean']:.2f} | {v['p10']:.2f} to {v['p90']:.2f} |" for k, v in e13['field_reference_by_labs'].items()]
        m = e13['reference_moves_when_one_lab_leaves']
        lines += ['', f"The reference of all {e13['n_labs']} labs moves {m['mean']:.2f} on average, {m['max']:.2f} at most, when one lab is removed.", '']
    return lines


def e14_section():
    """e14: the leaderboard. Markdown lines, none if the result is not there yet."""
    lines = []
    lb = load('e14-leaderboard.json')
    if lb:
        lines += ['## e14: the leaderboard', '', f"{lb['n_batches']} batches, {lb['n_labs']} labs, {lb['n_plates']:,} plates. Score: {lb['score']}.", '',
                  '| lab | batches | median score | best rank | longest streak | median centre | median tightness | median steadiness | median cells |',
                  '|---|---|---|---|---|---|---|---|---|']
        lines += [f"| {lab_name(v['lab'])} | {v['n_batches']} | {v['median_score']} | {v['best']['rank']} | {v['streak']['longest']} | {v['median_centre']} | "
                  f"{v['median_tightness']} | {v['median_steadiness']} | {v['median_cells']} |" for v in lb['by_lab']]
        lines += ['', '| rank | lab | batch | plates | score |', '|---|---|---|---|---|']
        lines += [f"| {r['rank']} | {lab_name(r['lab'])} | {r['batch']} | {r['n_plates']} | {r['score']} |" for r in lb['top']]
        lines += ['', 'Badges: ' + '; '.join(f"{k}: {lab_name(v)}" for k, v in lb['badges'].items()), '']
    return lines


def e15_section():
    """e15: can a frozen vision model place a raw image? Markdown lines, none if the result is not there yet."""
    lines = []
    e15 = load('e15-image-model.json')
    if e15:
        lines += ['## e15: can a frozen vision model place a raw image?', '', f"Model: {e15['model']}, no training on cells; one field of one untreated well per plate; whole batches held out.", '',
                  '| input | plates | labs | balanced accuracy | chance | nearest lab agrees with the profile map | lab 2 drift, image vs profile (Spearman) |', '|---|---|---|---|---|---|---|']
        for k, v in e15['inputs'].items():
            if 'balanced_accuracy' in v:
                lines.append(f"| {k} | {v['n_plates']:,} | {v['n_labs']} | {100 * v['balanced_accuracy']:.1f}% | {100 * v['chance']:.1f}% | {v['nearest_lab_agrees_with_profiles']} | {v['lab_2_drift']['spearman'] if v['lab_2_drift'] else 'n/a'} |")
        lines.append('')
    return lines


def e17_section():
    """e17: every input on the same labs, plates and wells. Markdown lines, none if the result is not there yet."""
    lines = []
    e17 = load('e17-same-labs-every-input.json')
    if e17:
        p, dr, nl, ps = e17['population'], e17['lab_2_drift'], e17['nearest_lab'], e17['paired_splits']
        st, fd, rel = e17['settings'], e17['settings']['profile_features_dropped'], e17['population']['relative_to_e15']
        n_deals = len(ps['deal_seeds'])
        lines += ['## e17: every input on the same labs, plates and wells', '',
                  f"{p['n_plates']:,} plates, {p['n_labs']} labs, {p['n_batches']} batches: the plates with a brightfield image. e15's DNA and RGB rows had "
                  f"{rel['e15_dna_and_rgb']['n_plates']:,} plates in {rel['e15_dna_and_rgb']['n_labs']} labs; {rel['note']}", '',
                  f"One DMSO well per plate, the imaged one: A02, an edge well, on {st['imaged_well_counts'].get('A02', 0):,} plates, C04 on {st['imaged_well_counts'].get('C04', 0)}, "
                  f"A23 on {st['imaged_well_counts'].get('A23', 0)}. Same wells, not same data: the profile summarises every site of the well, measured on 16-bit images "
                  f"in five channels; each image input is one 8-bit field of it.", '',
                  f"The profile leaves out {fd['count']} of its {fd['of_features']:,} columns: they never change inside a lab, because they are the size of the camera "
                  f"frame. Alone they name the lab {pct(fd['balanced_accuracy_alone']['seed_0'])} of the time; the images do not see the pixel count, though they still see scale and magnification. "
                  f"`profile_with_frame_columns` keeps them."
                  + (f" {e17['settings']['frame_sized_columns_kept']['count']} background-area columns still carry the frame size and stay in "
                     f"(alone: {pct(e17['settings']['frame_sized_columns_kept']['balanced_accuracy_alone']['seed_0'])})." if 'frame_sized_columns_kept' in st else ''), '',
                  f"Chance {pct(p['chance'])} for every row. Headline split: deal seed 0. {n_deals} deals: seeds {ps['deal_seeds'][0]} to {ps['deal_seeds'][-1]}, "
                  f"the same rule, every input on the same deal each time. Shuffled: training labels shuffled, {len(e17['inputs']['profile']['shuffled_labels']['seeds'])} seeds.", '',
                  f'| input | features | balanced accuracy, seed 0 | 95% interval, batches resampled | {n_deals} deals: median (min to max) | with C = 1 | shuffled, mean (max) | plates named wrongly |',
                  '|---|---|---|---|---|---|---|---|']
        for k, v in e17['inputs'].items():
            s, o, b = v['shuffled_labels'], ps['by_input'][k], v['batch_bootstrap_95']
            lines.append(f"| {k} | {v['n_features']:,} | {pct(v['balanced_accuracy'], 2)} | {pct(b[0], 2)} to {pct(b[1], 2)} | {pct(o['median'], 2)} ({pct(o['min'], 2)} to {pct(o['max'], 2)}) | "
                         f"{pct(v['C_1']['balanced_accuracy'], 2)} | {pct(s['mean'])} ({pct(s['max'])}) | {v['plates_named_wrongly']} |")
        c, dd = e17['compared_with_profile'], ps['image_minus_profile_by_input']
        lines += ['', f'| image input | minus profile, seed 0 | 95% interval | {n_deals} deals: median (min to max) | deals where the image is as good or better | '
                      'plates only it names | plates only the profile names |', '|---|---|---|---|---|---|---|']
        lines += [f"| {k} | {100 * v['difference_in_balanced_accuracy']:+.2f} points | {100 * v['difference_batch_bootstrap_95'][0]:+.2f} to {100 * v['difference_batch_bootstrap_95'][1]:+.2f} | "
                  f"{100 * dd[k]['median']:+.2f} ({100 * dd[k]['min']:+.2f} to {100 * dd[k]['max']:+.2f}) | {ps['seeds_image_at_least_as_good_as_profile'][k]} | "
                  f"{v['plates_only_this_right']} | {v['plates_only_profile_right']} |" for k, v in c.items()]
        cl, af, afc = dr['clipped_at_5'], dr['spearman_after_first_batch'], dr['clipped_at_5']['spearman_after_first_batch']
        lines += ['', f"Lab 2 drift on the same wells, the profile of the same well as reference: Spearman over {dr['n_batches']} batches, and over {af['n_batches']} "
                      f"with the first batch left out (it is 0 for every input by construction).", '',
                  f"| image input | with profile, {dr['n_batches']} batches | {af['n_batches']} batches | clipped at 5 | clipped, {af['n_batches']} batches |", '|---|---|---|---|---|']
        lines += [f"| {k} | {dr['spearman_with_profile_same_wells'][k]} | {af['with_profile_same_wells'][k]} | {cl['spearman_with_profile_same_wells'][k]} | "
                  f"{afc['with_profile_same_wells'][k]} |" for k in dr['spearman_with_profile_same_wells']]
        nu, nc = nl['image_agrees_with_profile_permutation_null'], nl['clipped_at_5']['image_agrees_with_profile_permutation_null']
        lines += ['', f"Nearest other lab, {nl['n_batches']} batches. Agreement by luck comes from a permutation null: the image's answers shuffled among the batches "
                      f"of the same lab, {int(nl['permutation_null'].split(' draws')[0]):,} draws. One in {nl['labs_to_choose_from']} at random "
                      f"({nl['n_batches'] * nl['chance_if_one_picked_at_random']:.1f} batches) "
                      + ('understates luck.' if min(v['expected_mean'] for v in nu.values()) > nl['n_batches'] * nl['chance_if_one_picked_at_random'] else 'is not the floor; the null is.'), '',
                  '| image input | agrees with profile | by luck: mean (95th percentile) | p | clipped at 5 | by luck | p |', '|---|---|---|---|---|---|---|']
        lines += [f"| {k} | {nl['image_agrees_with_profile_same_wells'][k]} | {nu[k]['expected_mean']:.1f} ({nu[k]['percentile_95']:.0f}) | {nu[k]['p_one_sided']:.4f} | "
                  f"{nl['clipped_at_5']['image_agrees_with_profile_same_wells'][k]} | {nc[k]['expected_mean']:.1f} ({nc[k]['percentile_95']:.0f}) | {nc[k]['p_one_sided']:.4f} |"
                  for k in nl['image_agrees_with_profile_same_wells']]
        lines += ['', f"The one-well profile against e9's drift: Spearman {dr['spearman_with_e9_from_baseline']['profile']} ({af['with_e9_from_baseline']['profile']} without the first batch), "
                      f"clipped {cl['spearman_with_e9_from_baseline']['profile']} ({afc['with_e9_from_baseline']['profile']}); "
                      f"its nearest lab agrees with e9's map in {nl['agrees_with_e9_map']['profile']} batches ({nl['e9_nearest_lab_outside_these_labs']} of e9's nearest labs are outside these {p['n_labs']}).", '']
    return lines


def e20_section():
    """e20: can the lab still be named after the move, and does the gain grow with the labs in the reference?"""
    lines = []
    e20 = load('e20-alignment-by-labs.json')
    if not e20:
        return lines
    S = e20['settings']
    lines += ['## e20: aligned on DMSO wells alone, is the lab still there, and does the gain grow as labs join?', '']
    if 'named' in e20:
        N = e20['named']
        lines += [f"Can the lab be named? {N['n_wells']:,} DMSO wells the move never saw, {N['n_plates']:,} plates, {N['n_batches']} batches, {N['n_labs']} labs; "
                  f"the other {N['n_wells_that_teach_the_move']:,} DMSO wells of the same plates teach the move. e1's classifier, whole plates held out "
                  f"{N['folds']} ways, the same wells in every row. Chance is {pct(N['chance'])}; lower means the lab is harder to name.", '',
                  '| what the classifier is given | balanced accuracy | lowest to highest fold |', '|---|---|---|']
        for name, r in N['balanced_accuracy'].items():
            lines.append(f"| {name} | {pct(r['balanced_accuracy'])} | {pct(min(r['per_fold']))} to {pct(max(r['per_fold']))} |")
        acc = {k: v['balanced_accuracy'] for k, v in N['balanced_accuracy'].items()}
        lines += ['', f"The centre aligns: to a straight-line classifier the lab goes from {pct(acc['as measured'])} to {pct(acc[FRAME])} in the field's frame "
                      f"({pct(acc['own controls'])} on own controls, {pct(acc[PLATE])} with only the plate's DMSO mean removed), "
                      f"against {pct(N['chance'])} by chance and {pct(acc['control: training labels shuffled'])} with shuffled labels. "
                      f"The spread does not: given each component's square as well, the same classifier names the lab {pct(acc[SQUARES])} "
                      f"of the time. The move is a shift and a rescale, not an eraser.", '']
    if e20.get('curve_status', 'complete') != 'complete':
        lines += [f"Curve over the number of reference labs: {e20['curve_status']}.", '']
    if 'curve' in e20:
        C = e20['curve']
        flat, top, fewest = C['flat_lines_in_the_ten_lab_space'], max(C['reference_labs']), C['fewest_reference_labs']
        lines += [f"Does the gain grow? {C['n_batches']} batches of {C['n_labs']} labs, each judged against all {top} other labs on {len(S['compounds'])} compounds; "
                  f"{S['batches_left_out_for_failed_positive_controls']} batches left out for failed positive controls. The reference is m of the other labs: "
                  f"{S['draws_per_m']} sets per judged lab and m (every set when fewer exist), and the 10th to 90th percentile is over draws of the whole field, "
                  f"one of its sets for each judged lab. Higher is better. Flat lines, in the {top}-lab space: as measured {flat['as measured']['agree']:.3f} agreement and "
                  f"{flat['as measured']['margin']:.3f} margin; own controls {flat['own controls']['agree']:.3f} and {flat['own controls']['margin']:.3f}.", '',
                  "| labs in the reference | agreement, field's frame | 10th to 90th | margin, field's frame | 10th to 90th | as measured in the same space: agreement, margin | control, labs dissolved: agreement, margin |",
                  '|---|---|---|---|---|---|---|']
        for m, r in C['by_reference_labs'].items():
            f, raw, mixed = r["field's frame"], r['as measured, same space'], r.get('control: labs dissolved')
            band = lambda v: f"{v['p10']:.3f} to {v['p90']:.3f}" if v['draws'] > 1 else 'one set'
            lines.append(f"| {m} | {f['agree']['mean']:.3f} | {band(f['agree'])} | {f['margin']['mean']:.3f} | {band(f['margin'])} | "
                         f"{raw['agree']['mean']:.3f}, {raw['margin']['mean']:.3f} | "
                         + (f"{mixed['agree']['mean']:.3f}, {mixed['margin']['mean']:.3f} |" if mixed else 'not run |'))
        w, g, h = C['control_wrong_controls'], C['gain_from_one_lab_to_all'], C['batches_higher_with_all_labs_than_with_one']
        lines += ['', f"From {fewest} reference lab{'s' if fewest > 1 else ''} to all {top}: agreement {g['agree']:+.3f} (higher in {h['agree']} batches), margin {g['margin']:+.3f} (higher in {h['margin']}). "
                      f"Control, each batch moved by another lab's DMSO wells ({w['agree']['draws']} shuffles, all {top} labs in the reference): "
                      f"agreement {w['agree']['mean']:.3f}, margin {w['margin']['mean']:.3f}.", '']
    return lines


def e21_section():
    """e21: does the field's frame lift a model's score on a lab it never saw?"""
    lines = []
    e21 = load('e21-auc-lift.json')
    if not e21:
        return lines
    S = e21['settings']
    forms = [k for k, v in e21.items() if isinstance(v, dict) and 'name the compound' in v]

    def lift(b):
        low, high = b['ci95']
        reads = 'higher' if low > 0 else 'lower' if high < 0 else 'null'
        return f"{b['mean']:+.4f} ({low:+.4f} to {high:+.4f}) | {b['labs_higher']} | {reads}"

    lines += ["## e21: does the field's frame lift a model's score on a lab it never saw?", '',
              f"{e21['n_wells']:,} positive-control wells, {e21['n_plates']:,} plates, {e21['n_labs']} labs, each lab held out in turn; "
              f"{S['batches_left_out_for_failed_positive_controls']} batches left out for failed positive controls. ROC AUC, chance 0.5, higher is better. "
              f"Lift is the field's frame minus the other arm on the same wells, mean over held-out labs, with a 95% interval from "
              f"{S['bootstrap_resamples']:,} resamples of the labs; null means the interval includes zero. All {e21['n_labs'] - 1} other labs train the model in this table.", '',
              "| compounds | task | model | as measured | own controls | field's frame | lift over as measured (95%) | labs higher | reads | lift over own controls (95%) | labs higher | reads | labs at 0.99 or more in every arm |",
              '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for form in forms:
        for task, models in e21[form].items():
            for model, r in models.items():
                if model.startswith('control'):
                    lines.append(f"| {form} | {task} | {model}, {r['draws_per_lab']} per lab | {r['auc']:.4f} ({r['ci95'][0]:.4f} to {r['ci95'][1]:.4f}), "
                                 f"{r['labs_above_one_half']} labs above 0.5 | | | | | | | | | |")
                else:
                    a = r['auc']
                    lines.append(f"| {form} | {task} | {model} | {a['as measured']:.4f} | {a['own controls']:.4f} | {a[FRAME]:.4f} | "
                                 f"{lift(r['lift_over_as_measured'])} | {lift(r['lift_over_own_controls'])} | {r['labs_at_0.99_or_more_in_every_arm']} |")
    overlap = lambda a, b: a['ci95'][0] <= b['ci95'][1] and b['ci95'][0] <= a['ci95'][1]
    ends, level = [], True
    for form in forms:
        for model, r in e21[form]['name the compound'].items():
            curve = r.get('by_training_labs')
            if curve:
                points = [p['lift_over_as_measured'] for p in curve.values()]
                level = level and all(overlap(p, points[-1]) for p in points)
                ends.append(f"{model}, {form}: {points[0]['mean']:+.3f} with one training lab, {points[-1]['mean']:+.3f} with {len(points)}")
    lines += ['', ('The lift does not grow with the number of training labs: its interval at every m overlaps the interval with all of them. '
                   if level else 'The lift changes with the number of training labs. ')
                  + f"Lift over as measured, {'; '.join(ends)}. The curve shows how much data the model has, not a dose-response of the frame.",
              '', f"Learning curve, name the compound: m training labs out of the other {e21['n_labs'] - 1}, {S['draws_per_m']} sets per held-out lab and m.", '',
              "| compounds | model | training labs | plates | as measured | own controls | field's frame | lift over as measured (95%) | labs higher | reads | lift over own controls (95%) | labs higher | reads |",
              '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for form in forms:
        for model, r in e21[form]['name the compound'].items():
            for m, p in r.get('by_training_labs', {}).items():
                a = p['auc']
                lines.append(f"| {form} | {model} | {m} | {p['train_plates']:,} | {a['as measured']:.4f} | {a['own controls']:.4f} | {a[FRAME]:.4f} | "
                             f"{lift(p['lift_over_as_measured'])} | {lift(p['lift_over_own_controls'])} |")
    lines.append('')
    return lines


def e22_section():
    """e22: share of variance by lab, batch, plate, drug and well position, as measured and in the field's frame."""
    e22 = load('e22-variance-by-factor.json')
    if not e22:
        return []
    P, inv = e22['profiles'], e22['inventory']
    arms = ['as measured', PLATE, FRAME]
    cell = lambda r, k=1: f"{pct(r['share'] * k, 2)}" + (f" ({pct(r['shuffled_mean'] * k, 2)})" if 'shuffled_mean' in r else '')
    total = lambda arm, design: P['arms'][arm]['nest' if design == 'position' else design]['total_variance_per_well']
    lines = ['## e22: how much does a well vary by lab, batch, plate, drug and well position?', '',
             f"Share of variance in e12's space ({e22['k']} components). {P['n_dmso_wells_measured']:,} DMSO wells the move never saw "
             f"(the other {P['n_dmso_wells_that_teach_the_move']:,} teach it) and {P['n_control_wells']:,} positive-control wells, "
             f"{P['n_plates']:,} plates, {P['n_batches']} batches, {P['n_labs']} labs. Every arm is shown as a share of the as-measured total of the same wells, "
             "so a factor the alignment leaves alone keeps its number (each arm's share of its own total is in the JSON). In brackets: the mean share over "
             f"{e22['shuffles']} shuffles of that factor's labels inside its parent; a factor counts only where it clears its own shuffled share. Lab to well add to 100% as measured; "
             "position is inside plates on the same total; drug is drug within plate among the eight controls, DMSO left out "
             f"({pct(inv['control_wells_whose_position_names_the_drug'])} of control wells sit in a well that, in their lab, holds only that drug).", '',
             '| factor | groups | ' + ' | '.join(arms) + ' |', '|---|---|---|---|---|']
    for name, design, key in (('lab', 'nest', 'lab'), ('batch within lab', 'nest', 'batch'), ('plate within batch', 'nest', 'plate'),
                              ('well, what is left', 'nest', 'well'), ('well row, inside plate', 'position', 'row'),
                              ('well column, inside plate', 'position', 'column'), ('edge ring, inside plate', 'position', 'edge ring'),
                              ('drug within plate (controls only)', 'drug', 'drug')):
        r = [P['arms'][a][design][key] for a in arms]
        lines.append(f"| {name} | {r[0]['n_groups']:,} | " + ' | '.join(cell(x, total(a, design) / total('as measured', design)) for a, x in zip(arms, r)) + ' |')
    drug = {a: P['arms'][a]['drug']['drug']['share'] * total(a, 'drug') for a in arms}
    lines += ['', 'Variance per DMSO well, each arm\'s total: ' + ', '.join(f"{a} {total(a, 'nest'):.1f}" for a in arms) + '. '
              f"The drug keeps exactly its variance when only the plate's DMSO mean is removed ({drug[PLATE]:.1f} against {drug['as measured']:.1f} per well); "
              f"the field's move stretches each batch's spread to the field's, so it grows {drug[FRAME] / drug[PLATE]:.1f} times there.", '']
    if e22.get('images'):
        lines += ["Images: e15's frozen-model embedding of one DMSO well per plate (site 1), each dimension z-scored over every plate. "
                  'One well a plate, so plate is what is left, and there is no second well to teach a move: as measured only.', '',
                  '| input | labs | batches | plates | lab | batch within lab | plate, what is left |', '|---|---|---|---|---|---|---|']
        for name, r in e22['images'].items():
            n = r['nest']
            lines.append(f"| {name} | {r['n_labs']} | {r['n_batches']} | {r['n_plates']:,} | {cell(n['lab'])} | {cell(n['batch'])} | {pct(n['plate']['share'])} |")
        lines.append('')
    for name, r in e22['not_testable'].items():
        lines += [f"Not testable from the cache, {name}: {r['why']} {r['what_would_make_it_testable']}", '']
    return lines


def e23_section():
    """e23: two batches of one lab with the same count, and what else moved."""
    e23 = load('e23-same-count-different-cells.json')
    if not e23:
        return []
    c, F, floor, m = e23['count'], e23['features'], e23['floor']['families'], e23['map']
    e13_between = load('e13-baseline-density.json')['field_reference_by_labs']['1']['mean']
    name = lambda b: 'Batch ' + b.rsplit('_', 1)[1]
    early, late = name(e23['early']['batch']), name(e23['late']['batch'])
    verdict = 'not significant' if not c['significant_at_0.05'] else 'significant'
    lines = ['## e23: same count, different cells', '',
             f"{lab_name(e23['lab'])}, DMSO wells, {early} ({e23['early']['date']}) against {late} ({e23['late']['date']}). {e23['selection'].capitalize()}. "
             f"Unit: {e23['unit']}.", '',
             f"Count ({c['quantity']}): {early} {c['mean'][0]:.2f} (SD {c['sd_across_plates'][0]:.2f}, {c['n_plates'][0]} plates, {c['n_wells'][0]} wells), "
             f"{late} {c['mean'][1]:.2f} (SD {c['sd_across_plates'][1]:.2f}, {c['n_plates'][1]} plates, {c['n_wells'][1]} wells). "
             f"Difference {c['difference']:+.3f} ({c['percent']:+.2f}%), 95% CI {c['ci95'][0]:+.2f} to {c['ci95'][1]:+.2f} "
             f"({c['percent_ci95'][0]:+.1f}% to {c['percent_ci95'][1]:+.1f}%). Welch t = {c['welch_t']:.3f}, df = {c['welch_df']:.2f}, p = {c['p_welch']:.3f}; "
             f"exact permutation p = {c['p_exact']:.3f} over {c['n_labelings']:,} labelings of the plates; Hedges' g = {c['hedges_g']:+.2f}. {verdict.capitalize()} at 0.05. "
             f"The interval is wide and this is not a test of equivalence. Share of well-to-well count variance between plates: "
             f"{pct(c['share_of_well_variance_between_plates'][0])} and {pct(c['share_of_well_variance_between_plates'][1])}, which is why the plate is the unit.", '',
             f"Every feature on one scale ({F['scale']}), late minus early over plate means. A family's size is the mean absolute shift of its features; "
             f"its interval resamples plates within each batch ({F['resamples']:,} draws); its p is the exact permutation of the batch labels "
             f"({F['n_labelings']:,} labelings); shuffled is the 95th percentile of the same size under those labelings; floor is the same size for "
             f"{name(e23['floor']['late'])} against {name(e23['floor']['early'])}, the batch run just before it. "
             f"Families were fixed by CellProfiler measurement type before the comparison. {F['all_moved']:,} of {F['n']:,} features have p under {F['alpha']} ({pct(F['share_moved'])}).", '',
             '| family | features | mean absolute shift (SD) | 95% interval | shuffled 95th | exact p | features moved | floor | on the slide |', '|---|---|---|---|---|---|---|---|---|']
    for g, v in sorted(F['families'].items(), key=lambda kv: -kv[1]['mean_abs_shift']):
        lines.append(f"| {g} | {v['n_features']:,} | {v['mean_abs_shift']:.2f} | {v['ci95'][0]:.2f} to {v['ci95'][1]:.2f} | {v['shuffled_p95']:.2f} | {v['p_exact']:.5f} | "
                     f"{pct(v['share_moved'])} | {floor[g]['mean_abs_shift']:.2f} | {'yes' if g in F['on_slide'] else ''} |")
    lines += ['', f"On the map, in all features: {early} to {late} is {m['batch_7_to_batch_11']:.2f} within-plate spreads; "
              f"{name(e23['floor']['early'])} to {name(e23['floor']['late'])} is {m['batch_before_to_batch_7']:.2f} "
              f"(spread {m['spread']} from {m['spread_from']}, the unit of e13's {e13_between:.1f} between two labs; {m['scaling']}).", '']
    return lines


def main():
    lines = ['# Results summary', '',
             'Generated by `analysis/summarise_results.py` from the JSON files in this folder.',
             'Data: JUMP Cell Painting, cpg0016, CC0. Untreated means DMSO wells.', '']

    for section in (e1_section, e1_redteam_section, e2_section, e1b_section, cell_count_section, e8_section,
                    e9_section, e9_redteam_section, e6_section, e10_section, e11_section, e12_section,
                    e13_section, e14_section, e15_section, e17_section, e20_section, e21_section, e22_section, e23_section):
        lines += section()

    (R / 'SUMMARY.md').write_text('\n'.join(lines))
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
