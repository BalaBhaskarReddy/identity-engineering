OPA ?= $(HOME)/.cache/identity-engineering/bin/opa
.PHONY: tools test opa-test clean
tools:
	sh ../_engines/fetch.sh
opa-test:
	$(OPA) test ../lab-28-device-aware-access/policy -v
test:
	python3 -m unittest discover -s tests -v
clean:
	rm -rf src/__pycache__ tests/__pycache__
