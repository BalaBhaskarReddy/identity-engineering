"""Lab 50 — Token exchange and cross-domain identity chaining (Chapter 15).

Teaching code: two in-process authorization servers. AS A (Enterprise One) implements RFC 8693 token exchange with
delegation (`act`), `may_act`, audience and scope down-scoping, RFC 9396 authorization_details, RFC 7662
introspection and RFC 7009 revocation. AS B (a partner domain) accepts JWT authorization grants (RFC 7523 as updated by
RFC 10070) issued by AS A, following the pattern of draft-ietf-oauth-identity-chaining. JWTs use PyJWT/cryptography.
All identifiers are illustrative; keys are generated per run.
"""
import secrets

import jwt
from cryptography.hazmat.primitives.asymmetric import ec

TE = "urn:ietf:params:oauth:grant-type:token-exchange"
JWT_BEARER = "urn:ietf:params:oauth:grant-type:jwt-bearer"
AT_TYPE = "urn:ietf:params:oauth:token-type:access_token"
JWT_TYPE = "urn:ietf:params:oauth:token-type:jwt"


class OAuthError(Exception):
    def __init__(self, error, description=""):
        super().__init__(f"{error}: {description}")
        self.error = error


class AS:
    TTL = 300

    def __init__(self, issuer: str):
        self.issuer, self.key = issuer, ec.generate_private_key(ec.SECP256R1())
        self.revoked, self.exchange_policy, self.trusted_issuers, self.subject_map = set(), {}, {}, {}
        self.resource_servers = {}  # client_id -> secret, allowed to introspect

    # -- issuing -------------------------------------------------------------------------------------------
    def issue(self, sub, client_id, aud, scope, now, typ="at+jwt", **extra) -> str:
        claims = {"iss": self.issuer, "sub": sub, "client_id": client_id, "aud": aud, "scope": " ".join(sorted(scope)),
                  "iat": int(now), "exp": int(now) + self.TTL, "jti": secrets.token_hex(8), **extra}
        return jwt.encode(claims, self.key, algorithm="ES256", headers={"typ": typ})

    def verify_own(self, token, audience, now, typ="at+jwt") -> dict:
        try:
            if jwt.get_unverified_header(token).get("typ") != typ:
                raise OAuthError("invalid_grant", f"token typ must be {typ}")
            claims = jwt.decode(token, self.key.public_key(), algorithms=["ES256"], audience=audience, issuer=self.issuer,
                                options={"verify_exp": False})
        except jwt.PyJWTError as exc:
            raise OAuthError("invalid_grant", f"token invalid: {exc}") from exc
        if claims["exp"] < now:
            raise OAuthError("invalid_grant", "token expired")
        if claims["jti"] in self.revoked:
            raise OAuthError("invalid_grant", "token revoked")
        return claims

    # -- RFC 8693 token exchange ---------------------------------------------------------------------------
    def allow_exchange(self, client_id, own_audience, targets: dict):
        """Policy: client_id, holding tokens whose aud is own_audience, may obtain tokens for targets {aud: max scope}."""
        self.exchange_policy[client_id] = (own_audience, targets)

    def token_exchange(self, client_id, form, now) -> dict:
        if form.get("grant_type") != TE:
            raise OAuthError("unsupported_grant_type", form.get("grant_type", ""))
        if form.get("subject_token_type") != AT_TYPE:                   # RFC 8693 §2.2.2: invalid_request
            raise OAuthError("invalid_request", "this server exchanges access-token subjects only")
        if client_id not in self.exchange_policy:
            raise OAuthError("unauthorized_client", "client may not exchange tokens")
        own_aud, targets = self.exchange_policy[client_id]
        subject = self.verify_own(form["subject_token"], own_aud, now)   # only tokens issued TO the exchanging service
        target = form.get("audience") or form.get("resource")
        if target not in targets:
            raise OAuthError("invalid_target", f"{target} not allowed for {client_id}")
        allowed = set(subject["scope"].split()) & targets[target]     # never more than the subject token or policy
        requested = set(form.get("scope", "").split()) or allowed
        granted = requested & allowed
        if requested - granted:
            raise OAuthError("invalid_scope", f"cannot obtain {sorted(requested - granted)}")
        extra = {}
        if "authorization_details" in subject:
            extra["authorization_details"] = subject["authorization_details"]   # passed on, never widened
        if "actor_token" in form:                                       # delegation: record who is acting
            if form.get("actor_token_type") != AT_TYPE:                 # REQUIRED with actor_token (RFC 8693 §2.1)
                raise OAuthError("invalid_request", "actor_token_type missing or unsupported")
            actor = self.verify_own(form["actor_token"], self.issuer, now)
            if actor.get("client_id") != client_id:                     # the actor is the authenticated client's own token
                raise OAuthError("invalid_request", "actor token was not issued to the authenticated client")
            may_act = subject.get("may_act")
            if may_act is not None and may_act.get("sub") != actor["sub"]:
                raise OAuthError("invalid_grant", "subject token does not allow this actor (may_act)")
            act = {"sub": actor["sub"]}
            if "act" in subject:
                act["act"] = subject["act"]                             # nested: the chain of prior actors
            extra["act"] = act
        elif "act" in subject:
            extra["act"] = subject["act"]
        sub = subject["sub"]
        # client_id names the client that requested THIS token (RFC 9068 §2.2): the exchanging client, not the original.
        token = self.issue(sub, client_id, target, granted, now, **extra)
        return {"access_token": token, "issued_token_type": AT_TYPE, "token_type": "Bearer", "expires_in": self.TTL,
                "scope": " ".join(sorted(granted))}

    # -- RFC 7662 introspection and RFC 7009 revocation ----------------------------------------------------
    def introspect(self, token, rs_client_id, rs_secret, now) -> dict:
        if self.resource_servers.get(rs_client_id) != rs_secret:
            raise OAuthError("invalid_client", "introspection requires an authenticated caller")
        try:
            claims = jwt.decode(token, self.key.public_key(), algorithms=["ES256"], options={"verify_aud": False,
                                                                                             "verify_exp": False})
        except jwt.PyJWTError:
            return {"active": False}
        if claims["exp"] < now or claims["jti"] in self.revoked:
            return {"active": False}                                    # say nothing more about inactive tokens
        return {"active": True, **{k: claims[k] for k in ("sub", "client_id", "aud", "scope", "exp", "iss")},
                **({"act": claims["act"]} if "act" in claims else {})}

    def revoke(self, token):
        try:
            self.revoked.add(jwt.decode(token, options={"verify_signature": False})["jti"])
        except jwt.PyJWTError:
            pass                                                        # RFC 7009: invalid tokens are not an error

    # -- cross-domain chaining (draft-ietf-oauth-identity-chaining pattern) --------------------------------
    def chaining_grant(self, client_id, form, other_issuer, now) -> dict:
        """AS A: exchange a local access token for a JWT authorization grant whose audience is AS B."""
        own_aud, targets = self.exchange_policy.get(client_id, (None, {}))
        if other_issuer not in targets:
            raise OAuthError("invalid_target", "chaining to that domain not allowed")
        subject = self.verify_own(form["subject_token"], own_aud, now)
        scope = set(form.get("scope", "").split()) & set(subject["scope"].split()) & targets[other_issuer]
        grant = self.issue(subject["sub"], client_id, other_issuer, scope, now, typ="JWT")
        return {"access_token": grant, "issued_token_type": JWT_TYPE, "token_type": "N_A"}

    def trust(self, issuer, public_key, subject_map: dict, max_scope: set):
        self.trusted_issuers[issuer] = (public_key, max_scope)
        self.subject_map[issuer] = subject_map

    def jwt_bearer(self, client_id, form, now) -> dict:
        """AS B: RFC 7523 authorization grant from a trusted foreign AS; issuer must be this AS's sole audience."""
        if form.get("grant_type") != JWT_BEARER:
            raise OAuthError("unsupported_grant_type", "")
        assertion = form["assertion"]
        iss = jwt.decode(assertion, options={"verify_signature": False}).get("iss")
        if iss not in self.trusted_issuers:
            raise OAuthError("invalid_grant", "assertion issuer not trusted")
        key, max_scope = self.trusted_issuers[iss]
        try:
            claims = jwt.decode(assertion, key, algorithms=["ES256"], audience=self.issuer, issuer=iss,
                                options={"verify_exp": False, "require": ["sub", "aud", "exp", "jti"]})
        except jwt.PyJWTError as exc:
            raise OAuthError("invalid_grant", f"assertion invalid: {exc}") from exc
        if claims["aud"] != self.issuer or claims["exp"] < now or claims["jti"] in self.revoked:
            raise OAuthError("invalid_grant", "audience must be exactly this issuer; not expired; not replayed")
        self.revoked.add(claims["jti"])                                 # one-time use
        local_sub = self.subject_map[iss].get(claims["sub"])
        if local_sub is None:
            raise OAuthError("invalid_grant", "no local account mapped for this foreign subject")
        scope = set(claims["scope"].split()) & max_scope
        return {"access_token": self.issue(local_sub, client_id, self.issuer + "/api", scope, now),
                "token_type": "Bearer", "expires_in": self.TTL}
