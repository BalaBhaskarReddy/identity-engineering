
.PHONY: tools test clean
tools:
	sh ../_engines/fetch.sh
test:
	python3 -m unittest discover -s tests -v
clean:
	rm -rf src/__pycache__ tests/__pycache__ .generated
