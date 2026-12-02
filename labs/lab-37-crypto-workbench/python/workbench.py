"""Lab 37 — Cryptographic workbench for identity engineers (Python part).

Each experiment is a function returning a dict with:
  id, kind, title, ok (True if the experiment behaved as the chapter says it should), and
  facts (observations printed by run.py and asserted by the tests).

kind is "demonstrates failure" when the experiment shows a misuse failing (an attack
succeeding against the unsafe construction), or "shows correct practice" when it only
exercises the safe construction. The chapter cites each experiment for what it actually shows.

Real cryptography uses the `cryptography` package (tested with 50.0.1 on Python 3.13, which
wraps OpenSSL and provides ML-KEM and ML-DSA). Three teaching modules (teaching_*.py) --
Deliberately vulnerable -- laboratory use only -- implement deliberately unsafe constructions so their failure can be demonstrated;
every result they produce is checked with the real library or hashlib.

All keys, secrets and messages are generated per run or are obviously illustrative.
Nothing here is a production implementation.
"""
import hashlib
import hmac
import os
import random
import secrets

from cryptography.exceptions import InvalidSignature, InvalidTag
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, ed25519, mldsa, mlkem, padding, rsa, x25519
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature, encode_dss_signature
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

import teaching_ecdsa
import teaching_mt
import teaching_sha256

RAW = (serialization.Encoding.Raw, serialization.PublicFormat.Raw)


def _verifies(fn) -> bool:
    try:
        fn()
        return True
    except (InvalidSignature, InvalidTag):
        return False


def hkdf(secret: bytes, info: bytes, length: int = 32, salt: bytes = None) -> bytes:
    return HKDF(algorithm=hashes.SHA256(), length=length, salt=salt, info=info).derive(secret)


# --- E01 -------------------------------------------------------------------
def e01_avalanche():
    a = hashlib.sha256(b"sub=asha;role=viewer").digest()
    b = hashlib.sha256(b"sub=asha;role=viewes").digest()   # one character changed
    diff = sum(bin(x ^ y).count("1") for x, y in zip(a, b))
    return {"id": "E01", "kind": "shows correct practice", "title": "Hash avalanche: one changed character flips about half the 256 output bits",
            "ok": 80 <= diff <= 176, "facts": {"bits_changed": diff, "of": 256}}


# --- E02 -------------------------------------------------------------------
def e02_length_extension():
    secret = secrets.token_bytes(16)                         # server-side key, unknown to the attacker
    msg = b"user=asha&role=viewer"
    naive_tag = hashlib.sha256(secret + msg).digest()        # WRONG: H(key || message) used as a MAC
    ext = b"&role=admin"
    forged_msg = msg + teaching_sha256.padding(len(secret) + len(msg)) + ext
    forged_tag = teaching_sha256.extend(naive_tag, len(secret) + len(msg), ext)
    naive_accepts = hmac.compare_digest(hashlib.sha256(secret + forged_msg).digest(), forged_tag)
    # The same attack against HMAC: extend the observed HMAC tag and offer it for the extended message.
    good_tag = hmac.new(secret, msg, hashlib.sha256).digest()
    hmac_forgery = teaching_sha256.extend(good_tag, len(secret) + len(msg), ext)
    hmac_accepts = hmac.compare_digest(hmac.new(secret, forged_msg, hashlib.sha256).digest(), hmac_forgery)
    return {"id": "E02", "kind": "demonstrates failure",
            "title": "Length extension: SHA-256(secret || msg) is forgeable; the same attack fails against HMAC",
            "ok": naive_accepts and not hmac_accepts,
            "facts": {"naive_mac_accepts_forgery": naive_accepts, "hmac_accepts_forgery": hmac_accepts}}


# --- E03 -------------------------------------------------------------------
def e03_hmac_compare():
    key = secrets.token_bytes(32)
    tag = hmac.new(key, b"session=7f3a", hashlib.sha256).digest()
    tampered = hmac.new(key, b"session=7f3b", hashlib.sha256).digest()
    # Shows the correct API only; it does not measure timing (a plain == would also pass these checks).
    return {"id": "E03", "kind": "shows correct practice", "title": "HMAC verification using a constant-time comparison API",
            "ok": hmac.compare_digest(tag, hmac.new(key, b"session=7f3a", hashlib.sha256).digest())
                  and not hmac.compare_digest(tag, tampered),
            "facts": {"tag_bytes": len(tag), "comparison": "hmac.compare_digest"}}


# --- E04 -------------------------------------------------------------------
def e04_predictable_tokens():
    victim = random.Random(os.urandom(16))                   # a server that (wrongly) uses `random`
    observed = [victim.getrandbits(32) for _ in range(624)]  # e.g. 624 identifiers it has handed out
    clone = teaching_mt.clone_from_outputs(observed)
    predicted = clone.getrandbits(128)
    actual = victim.getrandbits(128)                         # the next "random" reset token
    return {"id": "E04", "kind": "demonstrates failure", "title": "Tokens from `random` are predictable after 624 outputs; use `secrets`",
            "ok": predicted == actual,
            "facts": {"outputs_observed": 624, "next_token_predicted": predicted == actual,
                      "safe_alternative": "secrets.token_urlsafe(32)"}}


# --- E05 -------------------------------------------------------------------
def e05_aead():
    key = AESGCM.generate_key(bit_length=256)
    g = AESGCM(key)
    nonce = os.urandom(12)
    aad = b"aud=https://api.enterprise-one.test/reports"
    ct = g.encrypt(nonce, b'{"sub":"asha","exp":1767225600}', aad)
    flipped = bytearray(ct)
    flipped[5] ^= 0x01
    return {"id": "E05", "kind": "shows correct practice", "title": "AES-256-GCM: tampering and a different associated-data context are both detected",
            "ok": _verifies(lambda: g.decrypt(nonce, ct, aad))
                  and not _verifies(lambda: g.decrypt(nonce, bytes(flipped), aad))
                  and not _verifies(lambda: g.decrypt(nonce, ct, b"aud=https://api.enterprise-one.test/payments")),
            "facts": {"tag_bytes": 16, "nonce_bytes": 12}}


# --- E06 -------------------------------------------------------------------
def e06_nonce_reuse():
    g = AESGCM(AESGCM.generate_key(bit_length=256))
    nonce = os.urandom(12)                                    # reused below: the mistake
    p1 = b'{"sub":"asha","role":"viewer"}'
    p2 = b'{"sub":"omar","role":"approver"}'[:len(p1)]
    c1 = g.encrypt(nonce, p1, None)[:-16]
    c2 = g.encrypt(nonce, p2, None)[:-16]
    recovered = bytes(a ^ b ^ c for a, b, c in zip(c1, c2, p1))  # attacker knows (or guesses) p1
    return {"id": "E06", "kind": "demonstrates failure", "title": "GCM nonce reuse: two ciphertexts under one nonce reveal each other's plaintext",
            "ok": recovered == p2,
            "facts": {"second_plaintext_recovered": recovered == p2,
                      "note": "nonce reuse also exposes GCM's authentication key (not demonstrated)"}}


# --- E07 -------------------------------------------------------------------
def e07_hkdf():
    ikm = secrets.token_bytes(32)
    salt = secrets.token_bytes(16)
    k_cookie = hkdf(ikm, b"e1/session-cookie/v1", salt=salt)
    k_csrf = hkdf(ikm, b"e1/csrf-token/v1", salt=salt)
    again = hkdf(ikm, b"e1/session-cookie/v1", salt=salt)
    return {"id": "E07", "kind": "shows correct practice", "title": "HKDF: one secret, separate keys per purpose through the info label",
            "ok": k_cookie != k_csrf and k_cookie == again,
            "facts": {"keys_differ_by_purpose": k_cookie != k_csrf, "deterministic": k_cookie == again}}


# --- E08 -------------------------------------------------------------------
def e08_what_signatures_prove():
    sk = ed25519.Ed25519PrivateKey.generate()
    pk = sk.public_key()
    assertion = b'{"iss":"https://idp.enterprise-one.test","sub":"asha","aud":"hr-portal","iat":1767225600}'
    sig = sk.sign(assertion)
    replay_ok = _verifies(lambda: pk.verify(sig, assertion))         # same bytes tomorrow: still valid
    other_key = ed25519.Ed25519PrivateKey.generate().public_key()
    return {"id": "E08", "kind": "demonstrates failure",
            "title": "A signature proves who signed which bytes -- not freshness: a replayed assertion still verifies",
            "ok": replay_ok and not _verifies(lambda: pk.verify(sig, assertion.replace(b"asha", b"omar")))
                  and not _verifies(lambda: other_key.verify(sig, assertion)),
            "facts": {"replayed_signature_still_verifies": replay_ok,
                      "checks_left_to_the_relying_party": "exp/iat, aud, nonce or jti, sender binding"}}


# --- E09 -------------------------------------------------------------------
def e09_ecdsa_nonce_reuse():
    d = secrets.randbelow(teaching_ecdsa.N - 1) + 1
    victim_pub = ec.derive_private_key(d, ec.SECP256R1()).public_key()
    k = secrets.randbelow(teaching_ecdsa.N - 1) + 1                  # the bug: k reused for two messages
    m1, m2 = b"approve payment 1001", b"approve payment 1002"
    s1 = teaching_ecdsa.sign_with_k(d, m1, k)
    s2 = teaching_ecdsa.sign_with_k(d, m2, k)
    genuine = _verifies(lambda: victim_pub.verify(encode_dss_signature(*s1), m1, ec.ECDSA(hashes.SHA256())))
    d_found = teaching_ecdsa.recover_key(m1, s1, m2, s2)
    forger = ec.derive_private_key(d_found, ec.SECP256R1())
    forged = forger.sign(b"approve payment 9999 to attacker", ec.ECDSA(hashes.SHA256()))
    accepted = _verifies(lambda: victim_pub.verify(forged, b"approve payment 9999 to attacker", ec.ECDSA(hashes.SHA256())))
    return {"id": "E09", "kind": "demonstrates failure", "title": "ECDSA nonce reuse: two signatures with the same k reveal the private key",
            "ok": genuine and d_found == d and accepted,
            "facts": {"private_key_recovered": d_found == d, "forgery_accepted_by_real_verifier": accepted,
                      "defence": "library-generated or deterministic nonces (RFC 6979; FIPS 186-5), or EdDSA"}}


# --- E10 -------------------------------------------------------------------
def e10_signature_edge_cases():
    sk = ec.generate_private_key(ec.SECP256R1())
    pk = sk.public_key()
    msg = b"psychic paper"
    zero = encode_dss_signature(0, 0)                                  # CVE-2022-21449 shape
    zero_ok = _verifies(lambda: pk.verify(zero, msg, ec.ECDSA(hashes.SHA256())))
    r, s = decode_dss_signature(sk.sign(msg, ec.ECDSA(hashes.SHA256())))
    twin = encode_dss_signature(r, teaching_ecdsa.N - s)               # (r, n - s) is also valid
    twin_ok = _verifies(lambda: pk.verify(twin, msg, ec.ECDSA(hashes.SHA256())))
    return {"id": "E10", "kind": "demonstrates failure", "title": "Signature edge cases: r = s = 0 must be rejected; ECDSA signatures are malleable",
            "ok": (not zero_ok) and twin_ok,
            "facts": {"zero_signature_accepted": zero_ok, "high_s_twin_accepted": twin_ok,
                      "note": "the zero-signature half is a regression check; the twin half demonstrates malleability",
                      "lesson": "never use a signature value as a unique identifier or replay key"}}


# --- E11 -------------------------------------------------------------------
def e11_key_establishment():
    a, b = x25519.X25519PrivateKey.generate(), x25519.X25519PrivateKey.generate()
    ss_a, ss_b = a.exchange(b.public_key()), b.exchange(a.public_key())
    kem = mlkem.MLKEM768PrivateKey.generate()
    ss_send, ct = kem.public_key().encapsulate()
    ss_recv = kem.decapsulate(ct)
    # ILLUSTRATIVE hybrid: both secrets into one KDF together with the public values exchanged.
    # Standardized hybrids (e.g. X25519MLKEM768 in RFC 10024) define their own exact combination.
    transcript = a.public_key().public_bytes(*RAW) + b.public_key().public_bytes(*RAW) + ct
    k1 = hkdf(ss_a + ss_send, b"lab37 illustrative hybrid" + hashlib.sha256(transcript).digest())
    k2 = hkdf(ss_b + ss_recv, b"lab37 illustrative hybrid" + hashlib.sha256(transcript).digest())
    return {"id": "E11", "kind": "shows correct practice", "title": "Key establishment: X25519 agreement, ML-KEM-768 encapsulation, illustrative hybrid",
            "ok": ss_a == ss_b and ss_send == ss_recv and k1 == k2,
            "facts": {"x25519_shared_bytes": len(ss_a), "mlkem768_ciphertext_bytes": len(ct), "hybrid_keys_match": k1 == k2}}


# --- E12 -------------------------------------------------------------------
def e12_pq_signature():
    sk = mldsa.MLDSA65PrivateKey.generate()
    msg = b'{"iss":"https://idp.enterprise-one.test","sub":"asha"}'
    sig = sk.sign(msg)
    ok = _verifies(lambda: sk.public_key().verify(sig, msg))
    bad = _verifies(lambda: sk.public_key().verify(sig, msg + b" "))
    return {"id": "E12", "kind": "shows correct practice", "title": "ML-DSA-65 signs and verifies like any signature -- with much larger keys and signatures",
            "ok": ok and not bad, "facts": {"signature_bytes": len(sig), "public_key_bytes": len(sk.public_key().public_bytes(*RAW))}}


# --- E13 -------------------------------------------------------------------
class PinnedKey:
    """A verification key that carries the one algorithm it may be used with."""
    def __init__(self, kid, alg, key):
        self.kid, self.alg, self.key = kid, alg, key


def verify_pinned(keys, header, data, sig):
    """Verify with the key named by header['kid']; the algorithm comes from the key, not the message."""
    k = keys.get(header.get("kid"))
    if k is None or header.get("alg") != k.alg:
        return False
    if k.alg == "Ed25519":                         # fully specified JOSE identifier (RFC 9864)
        return _verifies(lambda: k.key.verify(sig, data))
    if k.alg == "ES256":                           # JWS form: 64 bytes, r || s (RFC 7518 section 3.4)
        if len(sig) != 64:
            return False
        der = encode_dss_signature(int.from_bytes(sig[:32], "big"), int.from_bytes(sig[32:], "big"))
        return _verifies(lambda: k.key.verify(der, data, ec.ECDSA(hashes.SHA256())))
    return False


def verify_naive(public_keys, header, data, sig):
    """Deliberately vulnerable -- laboratory use only. Trusts the header's alg, as early JWT libraries did."""
    alg = header.get("alg")
    if alg == "none":
        return True
    if alg == "HS256":                             # uses the public key bytes as an HMAC secret
        # (raw Ed25519 bytes here; the historical attacks used the PEM text of an RSA public key)
        secret = public_keys[header["kid"]].public_bytes(*RAW)
        return hmac.compare_digest(hmac.new(secret, data, hashlib.sha256).digest(), sig)
    return False


def _es256_jws_sig(priv, data):
    r, s = decode_dss_signature(priv.sign(data, ec.ECDSA(hashes.SHA256())))
    return r.to_bytes(32, "big") + s.to_bytes(32, "big")


def e13_algorithm_pinning():
    ed = ed25519.Ed25519PrivateKey.generate()
    p256 = ec.generate_private_key(ec.SECP256R1())
    keys = {"k1": PinnedKey("k1", "Ed25519", ed.public_key()), "k2": PinnedKey("k2", "ES256", p256.public_key())}
    data = b"payload"
    good_ed = verify_pinned(keys, {"kid": "k1", "alg": "Ed25519"}, data, ed.sign(data))
    good_es = verify_pinned(keys, {"kid": "k2", "alg": "ES256"}, data, _es256_jws_sig(p256, data))
    # Attacker's forgeries: no signature at all, and an HMAC keyed with the (public) verification key.
    pub = {"k1": ed.public_key()}
    forged_hs = hmac.new(ed.public_key().public_bytes(*RAW), b"attacker data", hashlib.sha256).digest()
    naive_none = verify_naive(pub, {"kid": "k1", "alg": "none"}, b"attacker data", b"")
    naive_hs = verify_naive(pub, {"kid": "k1", "alg": "HS256"}, b"attacker data", forged_hs)
    pinned_none = verify_pinned(keys, {"kid": "k1", "alg": "none"}, b"attacker data", b"")
    pinned_hs = verify_pinned(keys, {"kid": "k1", "alg": "HS256"}, b"attacker data", forged_hs)
    return {"id": "E13", "kind": "demonstrates failure",
            "title": "Algorithm from the message: a naive verifier accepts 'none' and HS256-with-public-key forgeries; a pinned one refuses",
            "ok": good_ed and good_es and naive_none and naive_hs and not pinned_none and not pinned_hs,
            "facts": {"naive_accepts_alg_none": naive_none, "naive_accepts_hs256_confusion": naive_hs,
                      "pinned_accepts_either": pinned_none or pinned_hs, "pinned_verifies_es256_jws": good_es}}


# --- E14 -------------------------------------------------------------------
def e14_unauthenticated_encryption():
    key, nonce = os.urandom(32), os.urandom(16)
    pt = b'{"sub":"asha","role":"viewer"}'
    enc = Cipher(algorithms.AES(key), modes.CTR(nonce)).encryptor()
    ct = bytearray(enc.update(pt) + enc.finalize())
    # Attacker who knows (or guesses) the plaintext layout rewrites "viewer" to "admin " without the key.
    i = pt.index(b"viewer")
    for j, (old, new) in enumerate(zip(b"viewer", b"admin ")):
        ct[i + j] ^= old ^ new
    dec = Cipher(algorithms.AES(key), modes.CTR(nonce)).decryptor()
    out = dec.update(bytes(ct)) + dec.finalize()
    return {"id": "E14", "kind": "demonstrates failure",
            "title": "Unauthenticated encryption (AES-CTR): ciphertext edited without the key decrypts silently to attacker's text",
            "ok": out == b'{"sub":"asha","role":"admin "}',
            "facts": {"tampered_plaintext": out.decode(), "integrity_check": "none in CTR mode", "fix": "AEAD (E05)"}}


# --- E15 -------------------------------------------------------------------
def e15_unauthenticated_key_exchange():
    alice, bob, mallory = (x25519.X25519PrivateKey.generate() for _ in range(3))
    # Neither side authenticates the public value it receives; Mallory substitutes her own both ways.
    k_alice = alice.exchange(mallory.public_key())
    k_bob = bob.exchange(mallory.public_key())
    k_mallory_alice = mallory.exchange(alice.public_key())
    k_mallory_bob = mallory.exchange(bob.public_key())
    return {"id": "E15", "kind": "demonstrates failure",
            "title": "Key exchange without peer authentication: a man in the middle shares a key with each side",
            "ok": k_alice == k_mallory_alice and k_bob == k_mallory_bob and k_alice != k_bob,
            "facts": {"mallory_has_alice_key": k_alice == k_mallory_alice, "mallory_has_bob_key": k_bob == k_mallory_bob,
                      "fix": "authenticate the handshake (certificates, signatures, pinned keys)"}}


# --- sizes (data for Figure 4A.5) -------------------------------------------
def measure_sizes():
    out = []
    e = ed25519.Ed25519PrivateKey.generate()
    out.append(("Ed25519", "signature", len(e.public_key().public_bytes(*RAW)), len(e.sign(b"m")), "RFC 8032; FIPS 186-5"))
    p = ec.generate_private_key(ec.SECP256R1())
    pub = len(p.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint))
    out.append(("ECDSA P-256", "signature", pub, len(_es256_jws_sig(p, b"m")),
                "FIPS 186-5 (JWS form: r and s concatenated, RFC 7518)"))
    r = rsa.generate_private_key(public_exponent=65537, key_size=3072)
    rsig = r.sign(b"m", padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=32), hashes.SHA256())
    nbytes = (r.public_key().public_numbers().n.bit_length() + 7) // 8
    out.append(("RSA-3072 (PSS)", "signature", nbytes, len(rsig), "RFC 8017 (public key shown as modulus bytes)"))
    for cls, nm in ((mldsa.MLDSA44PrivateKey, "ML-DSA-44"), (mldsa.MLDSA65PrivateKey, "ML-DSA-65"), (mldsa.MLDSA87PrivateKey, "ML-DSA-87")):
        k = cls.generate()
        out.append((nm, "signature", len(k.public_key().public_bytes(*RAW)), len(k.sign(b"m")), "FIPS 204"))
    x = x25519.X25519PrivateKey.generate()
    peer = x25519.X25519PrivateKey.generate().public_key()
    out.append(("X25519", "key establishment", len(x.public_key().public_bytes(*RAW)), len(peer.public_bytes(*RAW)),
                "RFC 7748 (second value: the peer's public value)"))
    for cls, nm in ((mlkem.MLKEM768PrivateKey, "ML-KEM-768"), (mlkem.MLKEM1024PrivateKey, "ML-KEM-1024")):
        k = cls.generate()
        _, ct = k.public_key().encapsulate()
        out.append((nm, "key establishment", len(k.public_key().public_bytes(*RAW)), len(ct), "FIPS 203 (second value: ciphertext)"))
    return [{"alg": a, "kind": kd, "public_key": pk, "output": o, "source": src} for a, kd, pk, o, src in out]


EXPERIMENTS = [e01_avalanche, e02_length_extension, e03_hmac_compare, e04_predictable_tokens, e05_aead,
               e06_nonce_reuse, e07_hkdf, e08_what_signatures_prove, e09_ecdsa_nonce_reuse,
               e10_signature_edge_cases, e11_key_establishment, e12_pq_signature, e13_algorithm_pinning,
               e14_unauthenticated_encryption, e15_unauthenticated_key_exchange]
