.PHONY: tools test clean
tools:
	@command -v slapd >/dev/null || (apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq slapd ldap-utils)
	@python3 -c "import ldap3" 2>/dev/null || python3 -m pip install "ldap3==2.9.1"
test:
	python3 -m unittest discover -s tests -v
clean:
	rm -rf src/__pycache__ tests/__pycache__ .generated
