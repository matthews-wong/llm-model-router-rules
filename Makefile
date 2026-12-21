.PHONY: test report validate

test:
	python3 -m unittest -q

report:
	python3 scripts/route_report.py

validate: test report
