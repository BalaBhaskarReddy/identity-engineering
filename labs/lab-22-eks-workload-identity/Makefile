.PHONY: tools test clean
tools:
	sh ../_engines/fetch.sh
test:
	python3 -m unittest discover -s tests -v
validate:
	cd terraform/good && terraform init -backend=false && terraform fmt -check && terraform validate
clean:
	rm -rf src/__pycache__ tests/__pycache__ terraform/good/.terraform
