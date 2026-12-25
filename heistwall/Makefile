.PHONY: test breaks proof smoke bench figures check all
test:                ## unit tests, random histories against the plain version
	python -m pytest -q
breaks:              ## break the library on purpose in 50 places
	python tests/break_it.py
proof:               ## the bound, by Z3 and by trying every order of events in a small world
	python proof/bound_z3.py && python proof/receivers_z3.py && python proof/explore.py
smoke:               ## one minute, checks that the benchmark runs
	python bench/run.py --smoke
bench:               ## everything in the paper, about 90 minutes on two cores
	python bench/run.py && python bench/run2.py main combined without cost size small few again traffic time waits guarantee && python bench/attack_us.py && python bench/speed.py && python bench/floor.py && python bench/strategies.py && python bench/run3.py main && python bench/run3.py turns && python bench/run3.py same_target && python bench/run3.py service && python bench/run3.py frozen && python bench/run3.py attacks
figures:
	python bench/figures.py
check:               ## every number in the paper against results/, and a few runs again
	python bench/check_paper.py && python bench/check_repeat.py
all: test proof check
