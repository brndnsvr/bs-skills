.PHONY: freehand check

freehand:
	./scripts/build-freehand.sh

# Fails if freehand/ is stale, a skill's tests fail, or a manifest is invalid.
# Skill tests need Python 3.10+.
check: freehand
	python3 -I -m unittest discover -s skills/quality-watch/evals -p 'test_*.py'
	git diff --exit-code -- freehand
	claude plugin validate .
