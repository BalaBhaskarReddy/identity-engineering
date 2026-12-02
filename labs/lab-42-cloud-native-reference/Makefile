.PHONY: tools test validate kind-admission kind-authn clean
tools:
	sh ../_engines/fetch.sh
test:
	python3 -m unittest discover -s tests -v
validate:
	cd terraform/reference && terraform init -backend=false && terraform fmt -check && terraform validate
# Local checks on a throwaway kind cluster (LOCAL_VALIDATION LV-04, LV-05). Need Docker, kind, kubectl; LV-05 also
# the labs venv (source ~/.venvs/identity-engineering/bin/activate). KEEP=1 keeps the cluster afterwards.
kind-admission:
	bash kind/lv04-admission.sh
kind-authn:
	bash kind/lv05-authn.sh
clean:
	rm -rf src/__pycache__ tests/__pycache__ tests/_tf terraform/reference/.terraform .generated
