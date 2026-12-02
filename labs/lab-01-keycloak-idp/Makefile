# Lab 01 — Build an identity provider using Keycloak (Chapter 4)
KC_VERSION ?= 26.8.2
KC_HOME    ?= .generated/keycloak-$(KC_VERSION)
BASE_URL   ?= http://localhost:8080
PY         ?= python3

.PHONY: init up up-local fetch-local validate test token down down-local clean clean-local

init:            ## generate keys, test password and realm files (all 0600); write .generated/.env
	$(PY) src/init_lab.py
	@umask 077; $(PY) -c "import secrets;print('E1_DB_PASSWORD='+secrets.token_urlsafe(18));print('E1_ADMIN_PASSWORD='+secrets.token_urlsafe(18))" > .generated/.env
	@echo "E1_UID=$$(id -u)" >> .generated/.env   # the container runs as this UID so it can read the 0600 realm files

up:              ## container path: Keycloak + PostgreSQL
	docker compose --env-file .generated/.env up -d
	@$(PY) tests/wait_ready.py $(BASE_URL)

up-local:        ## no-container path: Keycloak distribution on Java 21+, dev-file database
	@test -d $(KC_HOME) || $(MAKE) --no-print-directory fetch-local
	mkdir -p $(KC_HOME)/data/import && install -m 600 .generated/import/*.json $(KC_HOME)/data/import/
	set -a; . ./.generated/.env; set +a; KC_BOOTSTRAP_ADMIN_USERNAME=lab-admin KC_BOOTSTRAP_ADMIN_PASSWORD=$$E1_ADMIN_PASSWORD \
	  nohup $(KC_HOME)/bin/kc.sh start-dev --import-realm --http-port=8080 > .generated/keycloak.log 2>&1 & echo $$! > .generated/keycloak.pid
	@$(PY) tests/wait_ready.py $(BASE_URL)

fetch-local:     ## download the Keycloak distribution and verify its published SHA-1 before unpacking
	curl -fsSL -o .generated/kc.zip https://github.com/keycloak/keycloak/releases/download/$(KC_VERSION)/keycloak-$(KC_VERSION).zip
	curl -fsSL -o .generated/kc.zip.sha1 https://github.com/keycloak/keycloak/releases/download/$(KC_VERSION)/keycloak-$(KC_VERSION).zip.sha1
	echo "$$(cut -c1-40 .generated/kc.zip.sha1)  .generated/kc.zip" | sha1sum -c -
	unzip -q .generated/kc.zip -d .generated

validate:        ## positive and negative checks against the running server; exits non-zero on failure
	$(PY) tests/validate.py $(BASE_URL)

test:            ## offline tests of the teaching verifier (no server needed)
	$(PY) -m unittest tests/test_verifier.py -v

token:           ## print a decoded access token for the reporting service
	cd src && $(PY) show_token.py $(BASE_URL)

down:
	docker compose --env-file .generated/.env down

down-local:      ## stop the distribution started by up-local (by recorded PID; kc.sh starts java as a child)
	@if [ -f .generated/keycloak.pid ]; then \
	  pid=$$(cat .generated/keycloak.pid); pkill -TERM -P $$pid 2>/dev/null; kill $$pid 2>/dev/null; rm -f .generated/keycloak.pid; \
	  for i in $$(seq 1 30); do kill -0 $$pid 2>/dev/null || break; sleep 1; done; \
	fi
	@curl -s -o /dev/null $(BASE_URL) && echo "Keycloak still answering on $(BASE_URL)" && exit 1 || echo "Keycloak stopped"

clean-local: down-local   ## distribution path: stop and remove all generated material
	rm -rf .generated

clean: down       ## container path: remove containers, volumes and all generated material
	docker compose --env-file .generated/.env down -v
	rm -rf .generated
