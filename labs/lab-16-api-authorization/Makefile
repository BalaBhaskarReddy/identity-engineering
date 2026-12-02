OPA ?= $(HOME)/.cache/identity-engineering/bin/opa
.PHONY: tools opa-test test clean
tools:
	sh ../_engines/fetch.sh
opa-test:
	$(OPA) check --strict policy && $(OPA) test policy -v
test: opa-test
	python3 -m unittest discover -s tests -v
clean:
	rm -rf src/__pycache__ tests/__pycache__
