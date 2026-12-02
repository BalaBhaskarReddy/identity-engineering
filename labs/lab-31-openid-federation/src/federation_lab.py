"""Lab 31 — OpenID Federation: trust anchor, intermediate, leaves, trust chains, metadata policy and trust marks (Chapter 20).

Teaching code following OpenID Federation 1.1 (OpenID Final) for the protocol-independent core: Entity Configurations
(self-signed, typ entity-statement+jwt), Subordinate Statements from the federation fetch endpoint, trust chain resolution and
validation, a subset of metadata policy (merge and apply of value, add, default, one_of, subset_of, essential), the
max_path_length constraint, and Trust Marks. No HTTP: entities are looked up in a dictionary standing in for
/.well-known/openid-federation and the fetch endpoint. Entity identifiers are illustrative; keys are generated per run.
"""
import json
import secrets

import jwt
from cryptography.hazmat.primitives.asymmetric import ec

ES_TYP, TM_TYP = "entity-statement+jwt", "trust-mark+jwt"


class FederationError(Exception):
    pass


def _jwk(key, kid):
    d = json.loads(jwt.algorithms.ECAlgorithm.to_jwk(key.public_key()))
    return {**d, "kid": kid, "alg": "ES256", "use": "sig"}


class Entity:
    def __init__(self, entity_id: str, metadata: dict, authority_hints=(), trust_mark_issuers=None):
        self.id, self.metadata, self.authority_hints = entity_id, metadata, list(authority_hints)
        self.key, self.kid = ec.generate_private_key(ec.SECP256R1()), "k-" + secrets.token_hex(3)
        self.subordinates, self.trust_marks = {}, []
        self.trust_mark_issuers = trust_mark_issuers  # only meaningful for a trust anchor

    def jwks(self):
        return {"keys": [_jwk(self.key, self.kid)]}

    def sign(self, claims, typ=ES_TYP):
        return jwt.encode(claims, self.key, algorithm="ES256", headers={"kid": self.kid, "typ": typ})

    def entity_configuration(self, now) -> str:
        """Published at {entity_id}/.well-known/openid-federation; self-signed."""
        c = {"iss": self.id, "sub": self.id, "iat": int(now), "exp": int(now) + 86400, "jwks": self.jwks(),
             "metadata": self.metadata}
        if self.authority_hints:
            c["authority_hints"] = self.authority_hints
        if self.trust_marks:
            c["trust_marks"] = self.trust_marks
        if self.trust_mark_issuers:
            c["trust_mark_issuers"] = self.trust_mark_issuers
        return self.sign(c)

    def register(self, sub: "Entity", metadata_policy=None, constraints=None, lifetime=86400):
        self.subordinates[sub.id] = {"jwks": sub.jwks(), "metadata_policy": metadata_policy or {},
                                     "constraints": constraints or {}, "lifetime": lifetime}

    def fetch(self, sub_id: str, now) -> str:
        """Federation fetch endpoint: the superior's signed statement about a subordinate (its keys and policy)."""
        s = self.subordinates.get(sub_id)
        if s is None:
            raise FederationError(f"{self.id} has no subordinate {sub_id}")
        c = {"iss": self.id, "sub": sub_id, "iat": int(now), "exp": int(now) + s["lifetime"], "jwks": s["jwks"]}
        if s["metadata_policy"]:
            c["metadata_policy"] = s["metadata_policy"]
        if s["constraints"]:
            c["constraints"] = s["constraints"]
        return self.sign(c)

    def issue_trust_mark(self, sub_id: str, trust_mark_type: str, now, lifetime=86400) -> dict:
        tm = self.sign({"iss": self.id, "sub": sub_id, "trust_mark_type": trust_mark_type, "iat": int(now),
                        "exp": int(now) + lifetime}, typ=TM_TYP)
        return {"trust_mark_type": trust_mark_type, "trust_mark": tm}


def verify_statement(token: str, jwks: dict, now, expect_sub: str | None = None) -> dict:
    """Per-statement checks: explicit typ, ES256 only, kid present in the given JWKS, signature, sub, iat/exp."""
    header = jwt.get_unverified_header(token)
    if header.get("typ") != ES_TYP:
        raise FederationError(f"typ must be {ES_TYP}")
    keys = {k["kid"]: jwt.PyJWK(k).key for k in jwks.get("keys", [])}
    if header.get("kid") not in keys:
        raise FederationError("signing kid not in the keys vouched for by the next statement in the chain")
    try:
        c = jwt.decode(token, keys[header["kid"]], algorithms=["ES256"], options={"verify_exp": False, "verify_aud": False})
    except jwt.PyJWTError as exc:
        raise FederationError(f"signature invalid: {exc}") from exc
    if expect_sub is not None and c.get("sub") != expect_sub:
        raise FederationError("sub does not match")
    if c["exp"] < now or c["iat"] > now + 60:
        raise FederationError(f"statement from {c['iss']} expired or not yet valid")
    return c


class Resolver:
    """A relying party's trust-chain resolver configured with trust anchors (entity ID -> JWKS, obtained out of band)."""

    def __init__(self, trust_anchors: dict, directory: dict, max_depth=5):
        self.anchors, self.dir, self.max_depth = trust_anchors, directory, max_depth

    def _ec(self, entity_id, now):
        e = self.dir.get(entity_id)
        if e is None:
            raise FederationError(f"cannot fetch entity configuration of {entity_id}")
        token = e.entity_configuration(now)
        claims = jwt.decode(token, options={"verify_signature": False})
        return token, claims

    def resolve(self, leaf_id: str, now) -> dict:
        """Build a chain leaf -> ... -> trust anchor, validate it bottom-up, apply metadata policy, return resolved metadata."""
        leaf_token, leaf = self._ec(leaf_id, now)
        chain = self._walk(leaf_id, leaf, now, [], set())
        if chain is None:
            raise FederationError("no valid trust chain to a configured trust anchor")
        # Validate from the trust anchor downwards: each subordinate statement is verified with the superior's keys;
        # the leaf's own configuration must be signed with a key its immediate superior vouched for.
        policies, path_len = [], len(chain) - 1
        for i, (sub_id, stmt_token, superior_id) in enumerate(reversed(chain)):
            sup_keys = self.anchors[superior_id] if superior_id in self.anchors else self._verified_keys[superior_id]
            st = verify_statement(stmt_token, sup_keys, now, expect_sub=sub_id)
            if st["iss"] != superior_id:
                raise FederationError("iss of subordinate statement is not the superior")
            max_len = st.get("constraints", {}).get("max_path_length")
            remaining = max(0, len(chain) - 2 - i)                 # intermediates between this subject and the leaf
            if max_len is not None and remaining > max_len:
                raise FederationError(f"max_path_length {max_len} exceeded")
            self._verified_keys[sub_id] = st["jwks"]
            policies.append(st.get("metadata_policy", {}))
        leaf_claims = verify_statement(leaf_token, self._verified_keys[leaf_id], now, expect_sub=leaf_id)
        merged = merge_policies(policies)
        metadata = apply_policy(leaf_claims.get("metadata", {}), merged)
        return {"metadata": metadata, "trust_anchor": chain[-1][2], "intermediates": path_len,
                "trust_marks": self._trust_marks(leaf_claims, chain[-1][2], now)}

    _verified_keys: dict

    def _walk(self, sub_id, sub_claims, now, chain, seen):
        if len(chain) >= self.max_depth or sub_id in seen:
            return None
        seen = seen | {sub_id}
        for sup_id in sub_claims.get("authority_hints", []):
            try:
                sup_token, sup_claims = self._ec(sup_id, now)
                stmt = self.dir[sup_id].fetch(sub_id, now)
            except (FederationError, KeyError):
                continue
            link = chain + [(sub_id, stmt, sup_id)]
            if sup_id in self.anchors:
                # the trust anchor's own configuration must verify with the out-of-band anchor keys
                verify_statement(sup_token, self.anchors[sup_id], now, expect_sub=sup_id)
                self._verified_keys = {}
                self._anchor_config = jwt.decode(sup_token, options={"verify_signature": False})
                return link
            found = self._walk(sup_id, sup_claims, now, link, seen)
            if found:
                return found
        return None

    def _trust_marks(self, leaf_claims, anchor_id, now):
        allowed = self._anchor_config.get("trust_mark_issuers", {})
        valid = []
        for entry in leaf_claims.get("trust_marks", []):
            t = entry["trust_mark_type"]
            try:
                header = jwt.get_unverified_header(entry["trust_mark"])
                unverified = jwt.decode(entry["trust_mark"], options={"verify_signature": False})
                if header.get("typ") != TM_TYP or unverified["iss"] not in allowed.get(t, []):
                    continue                                      # issuer not authorised by the trust anchor for this type
                issuer = self.dir[unverified["iss"]]
                c = jwt.decode(entry["trust_mark"], issuer.key.public_key(), algorithms=["ES256"], options={"verify_exp": False})
                if c["sub"] == leaf_claims["sub"] and c["trust_mark_type"] == t and c["exp"] > now:
                    valid.append(t)
            except (jwt.PyJWTError, KeyError):
                continue
        return valid


# ---- metadata policy (subset of OpenID Federation §6.1) ------------------------------------------------------------
def merge_policies(policies: list) -> dict:
    """Merge policies from the trust anchor down; conflicts make the chain invalid."""
    merged = {}
    for pol in policies:
        for etype, params in pol.items():
            for param, ops in params.items():
                cur = merged.setdefault(etype, {}).setdefault(param, {})
                for op, val in ops.items():
                    if op not in cur:
                        cur[op] = val
                    elif op in ("subset_of", "one_of"):
                        cur[op] = [v for v in cur[op] if v in val]
                    elif op == "add":
                        cur[op] = cur[op] + [v for v in val if v not in cur[op]]
                    elif op == "essential":
                        cur[op] = cur[op] or val
                    elif cur[op] != val:                       # value, default
                        raise FederationError(f"policy conflict on {etype}.{param}.{op}")
    return merged


def apply_policy(metadata: dict, policy: dict) -> dict:
    out = json.loads(json.dumps(metadata))
    for etype, params in policy.items():
        md = out.setdefault(etype, {})
        for param, ops in params.items():
            if "value" in ops:
                md[param] = ops["value"]
            if "add" in ops:
                md[param] = list(md.get(param, [])) + [v for v in ops["add"] if v not in md.get(param, [])]
            if "default" in ops and param not in md:
                md[param] = ops["default"]
            if "one_of" in ops and param in md and md[param] not in ops["one_of"]:
                raise FederationError(f"{etype}.{param}={md[param]!r} not one of {ops['one_of']}")
            if "subset_of" in ops and param in md:
                md[param] = [v for v in md[param] if v in ops["subset_of"]]
                if not md[param]:
                    raise FederationError(f"{etype}.{param} has no value allowed by subset_of")
            if ops.get("essential") and param not in md:
                raise FederationError(f"{etype}.{param} is essential")
    return out
