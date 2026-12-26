PYTHON ?= ../.venv/bin/python

all: cut rollback battery

cut:
	$(PYTHON) power_cut.py

rollback:
	$(PYTHON) rollback.py

battery:
	$(PYTHON) battery.py

.PHONY: all cut rollback battery
