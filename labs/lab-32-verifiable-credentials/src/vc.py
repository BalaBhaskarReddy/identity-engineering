"""Lab 32 part B - issuance, presentation and verification of SD-JWT VCs with a token status list (Chapter 50).

TEACHING CODE (Python 3.13). The SD-JWT mechanics - salted disclosures, holder key binding (KB-JWT), verification -
come from the IETF reference implementation `sd-jwt` 0.10.4 (openwallet-foundation-labs, RFC 9901). Around it:
  * OpenID4VCI 1.0 shape: credential offer with a pre-authorized code and tx_code, token endpoint, nonce endpoint,
    credential endpoint with a `jwt` proof (typ openid4vci-proof+jwt) bound to a fresh c_nonce;
  * OpenID4VP 1.0 shape: a request with dcql_query, nonce, client_id and response_mode direct_post; the verifier
    checks the DCQL claims, the KB-JWT nonce and audience, the issuer against a trust list, and status;
  * a Token Status List (draft-ietf-oauth-status-list): 1 bit per credential, DEFLATE/ZLIB-compressed, signed JWT
    with typ statuslist+jwt.
No HTTP, no request objects, no DC API, no mdoc. Identifiers are illustrative; keys are generated per run.
"""
from __future__ import annotations

import base64
import hashlib
import json
import secrets
import zlib

import jwt
from jwcrypto.jwk import JWK
from sd_jwt.common import SDObj
from sd_jwt.holder import SDJWTHolder
from sd_jwt.issuer import SDJWTIssuer
from sd_jwt.verifier import SDJWTVerifier

PRE_AUTH = "urn:ietf:params:oauth:grant-type:pre-authorized_code"


class VCError(Exception):
    pass


def b64u(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def b64u_dec(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


# -- Token Status List ---------------------------------------------------------------------------------------------
class StatusList:
    """bits = 1: index i is bit (i % 8) of byte (i // 8), least significant bit first."""

    def __init__(self, uri: str, size: int = 1024):
        self.uri, self.bytes = uri, bytearray(size // 8)

    def set(self, index: int, revoked: bool = True):
        if revoked:
            self.bytes[index // 8] |= 1 << (index % 8)
        else:
            self.bytes[index // 8] &= ~(1 << (index % 8))

    def token(self, key: JWK, issuer: str, now: float) -> str:
        pem = key.export_to_pem(private_key=True, password=None)
        claims = {"sub": self.uri, "iss": issuer, "iat": int(now), "exp": int(now) + 3600,
                  "status_list": {"bits": 1, "lst": b64u(zlib.compress(bytes(self.bytes)))}}
        return jwt.encode(claims, pem, algorithm="ES256", headers={"typ": "statuslist+jwt"})


def status_of(status_token: str, issuer_key: JWK, index: int, expected_uri: str, now: float) -> int:
    if jwt.get_unverified_header(status_token).get("typ") != "statuslist+jwt":
        raise VCError("status list token has wrong typ")
    claims = jwt.decode(status_token, issuer_key.export_to_pem(), algorithms=["ES256"],
                        options={"verify_exp": False, "verify_iat": False})
    if claims["sub"] != expected_uri:
        raise VCError("status list token is for another list")
    if claims["exp"] <= now:
        raise VCError("status list token expired")
    bits = claims["status_list"]["bits"]
    if bits not in (1, 2, 4, 8):
        raise VCError("status list bits must be 1, 2, 4 or 8")
    raw = zlib.decompress(b64u_dec(claims["status_list"]["lst"]))
    if not 0 <= index < len(raw) * 8 // bits:                  # an index outside the list is an error, not "valid"
        raise VCError("status index outside the status list")
    position = index * bits                                    # least significant bits first within each byte
    return (raw[position // 8] >> (position % 8)) & ((1 << bits) - 1)


# -- Issuer (OpenID4VCI shape) ---------------------------------------------------------------------------------------
class Issuer:
    def __init__(self, issuer_id: str, vct: str):
        self.id, self.vct = issuer_id, vct
        self.key = JWK.generate(kty="EC", crv="P-256")
        self.offers, self.tokens, self.nonces, self.next_index = {}, {}, set(), 0
        self.status = StatusList(issuer_id + "/status/1")

    def metadata(self) -> dict:
        return {"credential_issuer": self.id, "credential_endpoint": self.id + "/credential",
                "nonce_endpoint": self.id + "/nonce",
                "credential_configurations_supported": {"E1AccountHolder": {"format": "dc+sd-jwt", "vct": self.vct}}}

    def offer(self, subject_claims: dict, tx_code: str) -> dict:
        code = secrets.token_urlsafe(16)
        self.offers[code] = {"claims": subject_claims, "tx_code": tx_code, "used": False}
        return {"credential_issuer": self.id, "credential_configuration_ids": ["E1AccountHolder"],
                "grants": {PRE_AUTH: {"pre-authorized_code": code, "tx_code": {"input_mode": "numeric", "length": len(tx_code)}}}}

    def token_endpoint(self, form: dict) -> dict:
        o = self.offers.get(form.get("pre-authorized_code"))
        if o is None or o["used"] or form.get("grant_type") != PRE_AUTH:
            raise VCError("invalid_grant: unknown or used pre-authorized code")
        if not secrets.compare_digest(form.get("tx_code", ""), o["tx_code"]):
            raise VCError("invalid_grant: wrong tx_code")
        o["used"] = True
        at = secrets.token_urlsafe(16)
        self.tokens[at] = o["claims"]
        return {"access_token": at, "token_type": "Bearer"}

    def nonce_endpoint(self) -> dict:
        n = secrets.token_urlsafe(16)
        self.nonces.add(n)
        return {"c_nonce": n}

    def credential_endpoint(self, access_token: str, request: dict, now: float, batch: int = 1) -> dict:
        claims = self.tokens.get(access_token)
        if claims is None:
            raise VCError("invalid_token")
        proof = request["proofs"]["jwt"][0]
        header = jwt.get_unverified_header(proof)
        if header.get("typ") != "openid4vci-proof+jwt":
            raise VCError("invalid_proof: typ")
        holder = JWK(**header["jwk"])
        body = jwt.decode(proof, holder.export_to_pem(), algorithms=["ES256"], audience=self.id,
                          options={"verify_iat": False})
        if body.get("nonce") not in self.nonces:
            raise VCError("invalid_nonce: unknown or replayed c_nonce")
        self.nonces.discard(body["nonce"])                       # one proof per nonce
        creds = []
        for _ in range(batch):                                   # batch issuance: one credential per presentation
            idx, self.next_index = self.next_index, self.next_index + 1
            payload = {"iss": self.id, "vct": self.vct, "iat": int(now), "exp": int(now) + 365 * 86400,
                       "cnf": {"jwk": holder.export_public(as_dict=True)},
                       "status": {"status_list": {"idx": idx, "uri": self.status.uri}}}
            payload.update({SDObj(k): v for k, v in claims.items()})   # every personal claim selectively disclosable
            creds.append({"credential": SDJWTIssuer(payload, self.key, extra_header_parameters={"typ": "dc+sd-jwt"}).sd_jwt_issuance,
                          "idx": idx})
        return {"credentials": creds}


# -- Wallet -----------------------------------------------------------------------------------------------------------
class Wallet:
    def __init__(self):
        self.key = JWK.generate(kty="EC", crv="P-256")
        self.creds = []

    def proof(self, issuer_id: str, c_nonce: str, now: float) -> str:
        pem = self.key.export_to_pem(private_key=True, password=None)
        return jwt.encode({"aud": issuer_id, "iat": int(now), "nonce": c_nonce}, pem, algorithm="ES256",
                          headers={"typ": "openid4vci-proof+jwt", "jwk": self.key.export_public(as_dict=True)})

    def store(self, response: dict):
        self.creds.extend(c["credential"] for c in response["credentials"])

    def present(self, request: dict, use: int = 0, key: JWK | None = None) -> dict:
        q = request["dcql_query"]["credentials"][0]
        wanted = {c["path"][0]: True for c in q.get("claims", [])}
        h = SDJWTHolder(self.creds[use])
        h.create_presentation(wanted, nonce=request["nonce"], aud=request["client_id"],
                              holder_key=key or self.key, sign_alg="ES256")
        return {"vp_token": {q["id"]: [h.sd_jwt_presentation]}, "state": request.get("state")}


MISSING = object()


def claim_at(payload, path: list):
    """Follow a DCQL claims path (strings select object members, integers array elements). Every element is
    followed, so ["age_equal_or_over", "18"] reaches the nested claim. null (all elements) is not supported here."""
    node = payload
    for step in path:
        if isinstance(step, str) and isinstance(node, dict) and step in node:
            node = node[step]
        elif isinstance(step, int) and not isinstance(step, bool) and isinstance(node, list) and 0 <= step < len(node):
            node = node[step]
        else:
            return MISSING
    return node


# -- Verifier (OpenID4VP shape) -------------------------------------------------------------------------------------------
class Verifier:
    def __init__(self, client_id: str, trust_list: dict, status_fetch):
        self.client_id, self.trust_list, self.status_fetch = client_id, trust_list, status_fetch
        self.pending = {}

    def request(self, vct: str, claims: list) -> dict:
        nonce, state = secrets.token_urlsafe(16), secrets.token_urlsafe(8)
        req = {"client_id": self.client_id, "response_type": "vp_token", "response_mode": "direct_post",
               "response_uri": "https://verify.enterprise-one.example/vp", "nonce": nonce, "state": state,
               "dcql_query": {"credentials": [{"id": "acct", "format": "dc+sd-jwt", "meta": {"vct_values": [vct]},
                                               "claims": [{"path": c if isinstance(c, list) else [c]} for c in claims]}]}}
        self.pending[state] = req
        return req

    def verify(self, response: dict, now: float) -> dict:
        req = self.pending.pop(response.get("state"), None)
        if req is None:
            raise VCError("unknown or replayed state")
        q = req["dcql_query"]["credentials"][0]
        presentation = response["vp_token"][q["id"]][0]
        unverified = json.loads(b64u_dec(presentation.split("~")[0].split(".")[1]))
        issuer_key = self.trust_list.get(unverified.get("iss"))
        if issuer_key is None:
            raise VCError("issuer not on the trust list")
        if json.loads(b64u_dec(presentation.split(".")[0])).get("typ") != "dc+sd-jwt":
            raise VCError("not an SD-JWT VC (typ)")
        try:
            payload = SDJWTVerifier(presentation, lambda iss, hdr: issuer_key, expected_aud=self.client_id,
                                    expected_nonce=req["nonce"]).get_verified_payload()
        except Exception as exc:                                    # signature, disclosure digest or KB-JWT failure
            raise VCError(f"presentation invalid: {exc}") from exc
        if payload["vct"] not in q["meta"]["vct_values"]:
            raise VCError("credential type not requested")
        if payload["exp"] <= now:
            raise VCError("credential expired")
        found = {"/".join(map(str, c["path"])): claim_at(payload, c["path"]) for c in q["claims"]}
        missing = [k for k, v in found.items() if v is MISSING]
        if missing:
            raise VCError(f"requested claims not disclosed: {missing}")
        st = payload["status"]["status_list"]
        if status_of(self.status_fetch(st["uri"]), issuer_key, st["idx"], st["uri"], now) != 0:
            raise VCError("credential revoked (status list)")
        return found


def issuer_signature(presentation: str) -> str:
    """The issuer-signed part is identical in every presentation of one credential: a correlation handle."""
    return hashlib.sha256(presentation.split("~")[0].encode()).hexdigest()
