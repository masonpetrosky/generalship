PYTHON ?= python3

.PHONY: check check-push hooks check-serial lint typecheck reproduce ranking bodart-army-sizes harbottle-check bodart-forward-test bodart-wins-above-average bodart-ratings-v8 bodart-final-test bodart-spreads bodart-nation-drift bodart-ratings-v7 bodart-page-readings bodart-ratings-v6 bodart-commander-robustness bodart-nation-era bodart-nation-confounding bodart-era-slope bodart-graded-vs-binary bodart-ratings-v5 bodart-louis-xiv bodart-tyw bodart-graded-multi bodart-graded-1701 bodart-ratings-v4 bodart-graded bodart-1701-1714 bodart-ratings-v3 bodart-syw bodart-ratings-v2 bodart-ratings bodart-bulk commander-comparison estimate-evaluation commander-ratings estimate-evaluation-v2 commander-ratings-v2 strength-imputation commander-ratings-v3 rating-uncertainty strength-imputation-v2 commander-ratings-v4 napoleonic-methods packet review-bundle
check:
	$(PYTHON) scripts/run_checks.py

# Every check on a clean copy of HEAD, on Python 3.11 and 3.15.
check-push:
	$(PYTHON) scripts/check_push.py

# Run check-push before every push from this clone and stop the push if it fails.
hooks:
	git config core.hooksPath .githooks

lint:
	ruff check generalship tests scripts

typecheck:
	pyrefly check

check-serial:
	$(PYTHON) -m unittest discover -s tests -v
	$(PYTHON) -m generalship.commander_comparison
	$(PYTHON) -m generalship.bodart_bulk
	$(PYTHON) -m generalship.bodart_ratings
	$(PYTHON) -m generalship.bodart_ratings_v2
	$(PYTHON) -m generalship.bodart_syw
	$(PYTHON) -m generalship.bodart_ratings_v3
	$(PYTHON) -m generalship.bodart_1701_1714
	$(PYTHON) -m generalship.bodart_graded
	$(PYTHON) -m generalship.bodart_ratings_v4
	$(PYTHON) -m generalship.bodart_graded_1701
	$(PYTHON) -m generalship.bodart_graded_multi
	$(PYTHON) -m generalship.bodart_tyw
	$(PYTHON) -m generalship.bodart_louis_xiv
	$(PYTHON) -m generalship.bodart_ratings_v5
	$(PYTHON) -m generalship.bodart_graded_vs_binary
	$(PYTHON) -m generalship.bodart_era_slope
	$(PYTHON) -m generalship.bodart_nation_confounding
	$(PYTHON) -m generalship.bodart_nation_era
	$(PYTHON) -m generalship.bodart_commander_robustness
	$(PYTHON) -m generalship.bodart_ratings_v6
	$(PYTHON) -m generalship.bodart_page_readings
	$(PYTHON) -m generalship.bodart_ratings_v7
	$(PYTHON) -m generalship.bodart_nation_drift
	$(PYTHON) -m generalship.bodart_spreads
	$(PYTHON) -m generalship.bodart_final_test
	$(PYTHON) -m generalship.bodart_ratings_v8
	$(PYTHON) -m generalship.bodart_wins_above_average
	$(PYTHON) -m generalship.bodart_forward_test
	$(PYTHON) -m generalship.harbottle_check
	$(PYTHON) -m generalship.bodart_army_sizes
	$(PYTHON) -m generalship.world_battles
	$(PYTHON) -m generalship.world_ranking
	$(PYTHON) -m generalship.greatest
	$(PYTHON) -m generalship check
	$(PYTHON) -m generalship.napoleonic_boundaries
	$(PYTHON) -m generalship.napoleonic_authority
	$(PYTHON) -m generalship.napoleonic_inventory
	$(PYTHON) -m generalship.napoleonic_measurement
	$(PYTHON) -m generalship.napoleonic_benchmark
	$(PYTHON) -m generalship.napoleonic_benchmark_report
	$(PYTHON) -m generalship.napoleonic_forward_diagnostic
	$(PYTHON) -m generalship.napoleonic_temporal_calibration
	$(PYTHON) -m generalship.napoleonic_temporal_calibration_report
	$(PYTHON) -m generalship.napoleonic_losses
	$(PYTHON) -m generalship.napoleonic_objectives
	$(PYTHON) -m generalship.napoleonic_context_admission

reproduce:
	$(PYTHON) -m generalship.bodart_bulk --write
	$(PYTHON) -m generalship.bodart_ratings --write
	$(PYTHON) -m generalship.bodart_ratings_v2 --write
	$(PYTHON) -m generalship.bodart_syw --write
	$(PYTHON) -m generalship.bodart_ratings_v3 --write
	$(PYTHON) -m generalship.bodart_1701_1714 --write
	$(PYTHON) -m generalship.bodart_graded --write
	$(PYTHON) -m generalship.bodart_ratings_v4 --write
	$(PYTHON) -m generalship.bodart_graded_1701 --write
	$(PYTHON) -m generalship.bodart_graded_multi --write
	$(PYTHON) -m generalship.bodart_tyw --write
	$(PYTHON) -m generalship.bodart_louis_xiv --write
	$(PYTHON) -m generalship.bodart_ratings_v5 --write
	$(PYTHON) -m generalship.bodart_graded_vs_binary --write
	$(PYTHON) -m generalship.bodart_era_slope --write
	$(PYTHON) -m generalship.bodart_nation_confounding --write
	$(PYTHON) -m generalship.bodart_nation_era --write
	$(PYTHON) -m generalship.bodart_commander_robustness --write
	$(PYTHON) -m generalship.bodart_ratings_v6 --write
	$(PYTHON) -m generalship.bodart_page_readings --write
	$(PYTHON) -m generalship.bodart_ratings_v7 --write
	$(PYTHON) -m generalship.bodart_nation_drift --write
	$(PYTHON) -m generalship.bodart_spreads --write
	$(PYTHON) -m generalship.bodart_final_test --write
	$(PYTHON) -m generalship.bodart_ratings_v8 --write
	$(PYTHON) -m generalship.bodart_wins_above_average --write
	$(PYTHON) -m generalship.bodart_forward_test --write
	$(PYTHON) -m generalship.harbottle_check --write
	$(PYTHON) -m generalship.bodart_army_sizes --write
	$(PYTHON) -m generalship.world_battles --write
	$(PYTHON) -m generalship.world_ranking --write
	$(PYTHON) -m generalship.greatest --write
	$(PYTHON) -m generalship.commander_comparison --write
	$(PYTHON) -m generalship.napoleonic_boundaries --write
	$(PYTHON) -m generalship.napoleonic_authority --write
	$(PYTHON) -m generalship.napoleonic_inventory --write
	$(PYTHON) -m generalship.napoleonic_measurement --write
	$(PYTHON) -m generalship.napoleonic_benchmark --write
	$(PYTHON) -m generalship.napoleonic_benchmark_report --write
	$(PYTHON) -m generalship.napoleonic_forward_diagnostic --write
	$(PYTHON) -m generalship.napoleonic_temporal_calibration --write
	$(PYTHON) -m generalship.napoleonic_temporal_calibration_report --write
	$(PYTHON) -m generalship.napoleonic_losses --write
	$(PYTHON) -m generalship.napoleonic_objectives --write
	$(PYTHON) -m generalship.napoleonic_context_admission --write
	$(PYTHON) -m generalship build

commander-comparison:
	$(PYTHON) -m generalship.commander_comparison --write

bodart-bulk:
	$(PYTHON) -m generalship.bodart_bulk --write

bodart-ratings:
	$(PYTHON) -m generalship.bodart_ratings --write

bodart-ratings-v2:
	$(PYTHON) -m generalship.bodart_ratings_v2 --write

bodart-syw:
	$(PYTHON) -m generalship.bodart_syw --write

bodart-ratings-v3:
	$(PYTHON) -m generalship.bodart_ratings_v3 --write

bodart-1701-1714:
	$(PYTHON) -m generalship.bodart_1701_1714 --write

bodart-graded:
	$(PYTHON) -m generalship.bodart_graded --write

bodart-ratings-v4:
	$(PYTHON) -m generalship.bodart_ratings_v4 --write

bodart-graded-1701:
	$(PYTHON) -m generalship.bodart_graded_1701 --write

bodart-graded-multi:
	$(PYTHON) -m generalship.bodart_graded_multi --write

bodart-tyw:
	$(PYTHON) -m generalship.bodart_tyw --write

bodart-louis-xiv:
	$(PYTHON) -m generalship.bodart_louis_xiv --write

bodart-ratings-v5:
	$(PYTHON) -m generalship.bodart_ratings_v5 --write

bodart-graded-vs-binary:
	$(PYTHON) -m generalship.bodart_graded_vs_binary --write

bodart-era-slope:
	$(PYTHON) -m generalship.bodart_era_slope --write

bodart-nation-confounding:
	$(PYTHON) -m generalship.bodart_nation_confounding --write

bodart-nation-era:
	$(PYTHON) -m generalship.bodart_nation_era --write

bodart-commander-robustness:
	$(PYTHON) -m generalship.bodart_commander_robustness --write

bodart-ratings-v7:
	$(PYTHON) -m generalship.bodart_ratings_v7 --write

bodart-nation-drift:
	$(PYTHON) -m generalship.bodart_nation_drift --write

bodart-ratings-v8:
	$(PYTHON) -m generalship.bodart_ratings_v8 --write

bodart-wins-above-average:
	$(PYTHON) -m generalship.bodart_wins_above_average --write

bodart-forward-test:
	$(PYTHON) -m generalship.bodart_forward_test --write

harbottle-check:
	$(PYTHON) -m generalship.harbottle_check --write

ranking:
	$(PYTHON) -m generalship.world_battles --write
	$(PYTHON) -m generalship.world_ranking --write
	$(PYTHON) -m generalship.greatest --write

bodart-army-sizes:
	$(PYTHON) -m generalship.bodart_army_sizes --write

bodart-final-test:
	$(PYTHON) -m generalship.bodart_final_test --write

bodart-spreads:
	$(PYTHON) -m generalship.bodart_spreads --write

bodart-ratings-v6:
	$(PYTHON) -m generalship.bodart_ratings_v6 --write

bodart-page-readings:
	$(PYTHON) -m generalship.bodart_page_readings --write

napoleonic-methods:
	$(PYTHON) -m generalship napoleonic-methods

estimate-evaluation:
	$(PYTHON) -m generalship estimate-evaluate

commander-ratings:
	$(PYTHON) -m generalship commander-ratings

estimate-evaluation-v2:
	$(PYTHON) -m generalship estimate-evaluate --version 2

commander-ratings-v2: estimate-evaluation-v2
	$(PYTHON) -m generalship commander-ratings --version 2

strength-imputation:
	$(PYTHON) -m generalship strength-imputation

commander-ratings-v3:
	$(PYTHON) -m generalship commander-ratings --version 3

rating-uncertainty:
	$(PYTHON) -m generalship rating-uncertainty --version 3

strength-imputation-v2:
	$(PYTHON) -m generalship strength-imputation --version 2

commander-ratings-v4:
	$(PYTHON) -m generalship commander-ratings --version 4

packet:
	$(PYTHON) -m generalship packet TN003

review-bundle:
	$(PYTHON) scripts/prepare_shiloh_review.py
