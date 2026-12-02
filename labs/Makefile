# Top-level lab runner.
#   make -C labs setup   create the labs' virtual environment, install requirements.txt, fetch OPA and the OpenFGA CLI
#   make -C labs test    run `make tools` + `make test` in every lab inside that environment, with a summary
#   make -C labs lab LAB=lab-07-saml-sso   run one lab the same way
# The venv lives outside the repository (default ~/.venvs/identity-engineering) so it works when the book sits on
# a Windows drive under WSL (/mnt/d/...), where creating a venv is slow and its symlinks can fail.
IE_VENV ?= $(HOME)/.venvs/identity-engineering
PYTHON  ?= python3
export VIRTUAL_ENV := $(IE_VENV)
export PATH := $(IE_VENV)/bin:$(PATH)

.PHONY: setup test lab clean-venv

setup:
	@$(PYTHON) -c "import venv, ensurepip" 2>/dev/null || { echo "Python venv support is missing. On Ubuntu/Debian: sudo apt-get install -y python3-venv"; exit 1; }
	@[ -x "$(IE_VENV)/bin/python3" ] || $(PYTHON) -m venv "$(IE_VENV)"
	"$(IE_VENV)/bin/python3" -m pip install --upgrade pip
	"$(IE_VENV)/bin/python3" -m pip install -r requirements.txt
	sh _engines/fetch.sh

test:
	@[ -x "$(IE_VENV)/bin/python3" ] || { echo "Run 'make -C labs setup' first."; exit 1; }
	@sh _engines/run-all.sh

lab:
	@[ -n "$(LAB)" ] || { echo "Usage: make -C labs lab LAB=lab-07-saml-sso"; exit 1; }
	@if grep -q '^tools:' "$(LAB)/Makefile"; then $(MAKE) -C "$(LAB)" tools; fi
	$(MAKE) -C "$(LAB)" test

clean-venv:
	rm -rf "$(IE_VENV)"
