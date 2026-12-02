.PHONY: tools test test-other-uid clean
tools:
	sh ../_engines/fetch.sh
test:
	python3 -m unittest discover -s tests -v
# The kernel-attestation denial test starts a client as uid 65534, which needs root. Uses the active python3 (the venv).
test-other-uid:
	sudo "$$(command -v python3)" -m unittest tests.test_spire.Lab21.test_kernel_attestation_denies_other_uid -v
clean:
	rm -rf src/__pycache__ tests/__pycache__ .generated
