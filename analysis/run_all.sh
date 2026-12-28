#!/bin/sh
# Every analysis, in order, from the repository root. About three hours the first time,
# almost all of it download; the pulls resume if interrupted.
set -e
export PYTHONPATH=analysis
python -m unittest discover analysis/tests
python analysis/e1_pull_wells.py
python analysis/e8_pull_wells.py
python analysis/e1_lab_classifier.py --perms 1
python analysis/e1_vote.py 1053600681
python analysis/e1_redteam.py
python analysis/e2_plate_position.py 1053600681
python analysis/e1b_drift.py source_2
python analysis/plate_cell_count.py 1053600681
python analysis/e9_replay.py
python analysis/e9_replay.py source_2 --redteam
python analysis/e6_what_moved.py source_2
python analysis/e6_what_moved.py source_2 20210830_Batch_11 -first-flag
python analysis/e10_certificate_predicts_answer.py
python analysis/e11_known_answer.py
python analysis/e12_field_normalization.py
for k in 100 400; do python analysis/e12_field_normalization.py --k $k --tag=-k$k; done
python analysis/e12_field_normalization.py --shrink 0.05 --tag=-shrink05
python analysis/e12_field_normalization.py --shrink 0.5 --tag=-shrink50
python analysis/e13_baseline_density.py
python analysis/e20_alignment_by_labs.py      # about an hour: its docstring has the measured time
python analysis/e21_auc_lift.py
python analysis/lift_figures.py
python analysis/e14_leaderboard.py
python analysis/e15_pull_images.py
python analysis/a5_pair.py
python analysis/e15_image_model.py
python analysis/e8_same_drug_different_answer.py
python analysis/e8_redteam.py
python analysis/e16_same_perturbation.py
python analysis/e17_same_labs_every_input.py
python analysis/e22_variance_by_factor.py   # after e15_image_model: it reads its embeddings
python analysis/e23_same_count_different_cells.py   # after e9_replay and e13: it reads the field's spread and the map's unit
python analysis/summarise_results.py
python analysis/e19_rank_order.py
