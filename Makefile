.PHONY: freehand check

freehand:
	./scripts/build-freehand.sh

# Fails if freehand/ is stale or a manifest is invalid.
check: freehand
	git diff --exit-code -- freehand
	claude plugin validate .
