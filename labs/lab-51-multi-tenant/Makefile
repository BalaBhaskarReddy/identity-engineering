FGA ?= $(HOME)/.cache/identity-engineering/bin/fga
.PHONY: tools fga-test test clean
tools:
	sh ../_engines/fetch.sh
fga-test:
	$(FGA) model test --tests model/tenants.fga.yaml
test: fga-test
	python3 -m unittest discover -s tests -v
clean:
	rm -rf src/__pycache__ tests/__pycache__
