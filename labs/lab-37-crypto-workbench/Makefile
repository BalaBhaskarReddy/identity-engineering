.PHONY: all python java test sizes clean

all: python java test

python:
	cd python && python3 run.py

java:
	cd java && java CryptoWorkbench.java

test:
	python3 -m unittest discover -s tests -v

# Regenerates the measured sizes used by Figure 4A.5 (publication/html/figures/src/ch04a_data.py reads this file).
sizes:
	cd python && python3 run.py --sizes ../expected/sizes.json

clean:
	rm -rf python/__pycache__ tests/__pycache__
