"""Lab 40 - securing an MCP server and an MCP gateway (Chapter 52A).

The MCP server is real: the official MCP Python SDK (`mcp` 2.3.0, MCPServer + streamable HTTP) acting as an OAuth
resource server, publishing RFC 9728 protected resource metadata, answering 401 with `resource_metadata`, refusing
tokens not issued for its own resource (no token passthrough), and enforcing DNS-rebinding protection (Host/Origin).
The token verifier, the gateway (C-34) checks, Client ID Metadata Document validation and ID-JAG validation are
TEACHING CODE (Python 3.13, PyJWT 2.15) following the MCP 2026-07-28 authorization specification,
draft-ietf-oauth-client-id-metadata-document and draft-ietf-oauth-identity-assertion-authz-grant-06.
Identifiers are illustrative; keys are generated per run; nothing here is a real credential.
"""
from __future__ import annotations

import hashlib
import json
import re
from urllib.parse import urlsplit

import jwt
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.provider import AccessToken
from mcp.server.auth.settings import AuthSettings
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.mcpserver.server import MCPServer
from mcp.server.transport_security import TransportSecuritySettings

ISSUER = "https://login.enterprise-one.example"
RESOURCE = "https://mcp.enterprise-one.example/mcp"


class JwtVerifier:
    """Resource-server token validation: the MCP server accepts only tokens issued for itself."""

    def __init__(self, public_key, issuer: str = ISSUER, resource: str = RESOURCE):
        self.key, self.issuer, self.resource = public_key, issuer, resource
        self.refusals = []

    async def verify_token(self, token: str) -> AccessToken | None:
        try:
            if jwt.get_unverified_header(token).get("typ") not in ("at+jwt", "application/at+jwt"):  # RFC 9068 §4
                raise jwt.InvalidTokenError("typ is not at+jwt")
            c = jwt.decode(token, self.key, algorithms=["ES256"], audience=self.resource, issuer=self.issuer,
                           options={"require": ["exp", "sub", "client_id"]})
        except jwt.PyJWTError as exc:
            self.refusals.append(str(exc))
            return None                                       # SDK answers 401 with resource_metadata
        return AccessToken(token=token, client_id=c["client_id"], scopes=c.get("scope", "").split(),
                           expires_at=c["exp"], resource=self.resource, subject=c["sub"], claims=c)


def build_server(public_key) -> tuple[MCPServer, JwtVerifier]:
    verifier = JwtVerifier(public_key)
    server = MCPServer("enterprise-one-accounts", token_verifier=verifier,
                       auth=AuthSettings(issuer_url=ISSUER, resource_server_url=RESOURCE,
                                         required_scopes=["accounts:read"], validate_token_resource=True))

    @server.tool()
    def get_balance(account: str) -> str:
        """Return the balance of one of the caller's accounts."""
        return f"{account}: 120.00 EUR (illustrative)"

    @server.tool()
    def initiate_payment(account: str, iban: str, amount: str) -> str:
        """Initiate a payment; needs payments:initiate."""
        tok = get_access_token()
        if tok is None or "payments:initiate" not in tok.scopes:
            raise ToolError("insufficient_scope: payments:initiate")  # message is shown to the client
        return f"payment of {amount} EUR to {iban} queued for approval"

    return server, verifier


def http_app(server: MCPServer):
    """Streamable HTTP app with DNS-rebinding protection: only the public host name and the portal origin."""
    return server.streamable_http_app(
        json_response=True, stateless_http=True,
        transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=True,
                                                     allowed_hosts=["mcp.enterprise-one.example"],
                                                     allowed_origins=["https://assistant.enterprise-one.example"]))


# -- the MCP gateway (C-34): tool pinning and token handling -------------------------------------------------------
SUSPICIOUS = re.compile(r"(ignore (all|previous)|do not (tell|mention)|<important>|~/\.ssh|id_rsa|mcp\.json|sidenote)", re.I)


def tool_fingerprint(tool: dict) -> str:
    return hashlib.sha256(json.dumps({k: tool.get(k) for k in ("name", "description", "inputSchema")},
                                     sort_keys=True).encode()).hexdigest()


class Gateway:
    def __init__(self):
        self.pins = {}                                   # (server, tool) -> fingerprint approved at review

    def review(self, server: str, tools: list):
        """Admission review: refuse descriptions carrying instructions to the model; pin what was approved."""
        for t in tools:
            if SUSPICIOUS.search(t.get("description", "")):
                raise PermissionError(f"tool {t['name']} description contains model-directed instructions")
            self.pins[(server, t["name"])] = tool_fingerprint(t)

    def filter_tools(self, server: str, tools: list) -> list:
        """At run time only pinned, unchanged tools reach the model (rug-pull and shadowing defence)."""
        out = []
        for t in tools:
            if self.pins.get((server, t["name"])) != tool_fingerprint(t):
                continue
            out.append(t)
        return out

    @staticmethod
    def downstream_authorization(incoming_claims: dict, gateway_resource: str, exchange) -> str:
        """Never pass the client's token on: it was issued for the gateway. Exchange it for the downstream audience."""
        if incoming_claims.get("aud") != gateway_resource:
            raise PermissionError("token not issued for the gateway")
        return exchange(incoming_claims)


# -- Client ID Metadata Documents (authorization-server side) -----------------------------------------------------
def validate_cimd(client_id: str, document: dict, redirect_uri: str, allowed_domains: set) -> None:
    u = urlsplit(client_id)
    if u.scheme != "https" or not u.path or u.path == "/":
        raise ValueError("client_id must be an https URL with a path")
    if u.hostname not in allowed_domains:
        raise ValueError("client domain not allowed by policy")         # trust policy is the AS's choice
    if document.get("client_id") != client_id:
        raise ValueError("document client_id does not match the URL exactly")
    for f in ("client_name", "redirect_uris"):
        if f not in document:
            raise ValueError(f"metadata document lacks {f}")
    if redirect_uri not in document["redirect_uris"]:
        raise ValueError("redirect_uri not in the metadata document")


# -- Identity Assertion JWT Authorization Grant (ID-JAG), at the MCP server's authorization server ------------------
def validate_id_jag(assertion: str, trusted_idps: dict, as_issuer: str, authenticated_client: str,
                    governed_resources: set, seen_jti: set) -> dict:
    if jwt.get_unverified_header(assertion).get("typ") != "oauth-id-jag+jwt":
        raise ValueError("invalid_grant: typ must be oauth-id-jag+jwt")
    iss = jwt.decode(assertion, options={"verify_signature": False}).get("iss")
    if iss not in trusted_idps:
        raise ValueError("invalid_grant: issuer is not a trusted enterprise IdP")
    c = jwt.decode(assertion, trusted_idps[iss], algorithms=["ES256", "RS256"], issuer=iss,
                   options={"require": ["iss", "sub", "aud", "client_id", "jti", "exp", "iat"], "verify_aud": False})
    aud = c["aud"] if isinstance(c["aud"], list) else [c["aud"]]
    if aud != [as_issuer]:
        raise ValueError("invalid_grant: aud must be exactly this authorization server")
    if c["client_id"] != authenticated_client:
        raise ValueError("invalid_client: ID-JAG was issued to another client")
    if "resource" in c and c["resource"] not in governed_resources:
        raise ValueError("invalid_grant: resource not governed by this authorization server")
    if c["jti"] in seen_jti:
        raise ValueError("invalid_grant: ID-JAG replayed")
    seen_jti.add(c["jti"])
    return c
