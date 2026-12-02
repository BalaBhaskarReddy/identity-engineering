.PHONY: tools fixtures test clean
tools:
	sh ../_engines/fetch.sh
fixtures:
	python3 fixtures/generate.py
test:
	python3 -m unittest discover -s tests -v
clean:
	rm -rf src/__pycache__ tests/__pycache__ tests/_tmp_fixture
