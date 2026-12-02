"""Test OIDC issuer for LV-05: serves $IE_WORK/www (default /work/www) (discovery documents and JWKS) over HTTPS on port 8443.
Runs inside a python:3.12-slim container attached to the kind Docker network as 'ie-issuer'. Standard library only."""
import functools
import http.server
import os
import ssl

WORK = os.environ.get("IE_WORK", "/work")          # mount point in the container; overridable for local testing

class JsonHandler(http.server.SimpleHTTPRequestHandler):
    # The discovery document has no file extension; serve everything here as JSON.
    extensions_map = {"": "application/json", ".json": "application/json"}


handler = functools.partial(JsonHandler, directory=f"{WORK}/www")
server = http.server.ThreadingHTTPServer(("0.0.0.0", 8443), handler)
ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ctx.load_cert_chain(f"{WORK}/issuer.pem", f"{WORK}/issuer.key")
server.socket = ctx.wrap_socket(server.socket, server_side=True)
print("test issuer listening on https://ie-issuer:8443", flush=True)
server.serve_forever()
