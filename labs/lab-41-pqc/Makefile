.PHONY: tools test pki tls-hybrid clean
tools:
	sh ../_engines/fetch.sh
test:
	python3 -m unittest discover -s tests -v
pki:
	python3 -c "import sys; sys.path.insert(0,'src'); import pqc, pathlib; from cryptography.hazmat.primitives import serialization as s; d=pathlib.Path('.generated'); d.mkdir(exist_ok=True); k,c=pqc.build_chain('pq'); [(d/f'{n}.pem').write_bytes(x.public_bytes(s.Encoding.PEM)) for n,x in zip(('leaf','issuing','root'),c)]; print('wrote', sorted(p.name for p in d.iterdir()))"
# LV-09: real TLS 1.3 handshakes with X25519MLKEM768 in a throwaway container with OpenSSL >= 3.5
# (default image alpine:3.24; override OPENSSL_IMAGE). Needs Docker only.
tls-hybrid:
	bash docker/lv09-hybrid-tls.sh
clean:
	rm -rf src/__pycache__ tests/__pycache__ .generated
