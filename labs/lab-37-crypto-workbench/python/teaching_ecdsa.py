"""Minimal P-256 arithmetic for Lab 37, experiment E09 (ECDSA nonce reuse).

Deliberately vulnerable — laboratory use only. TEACHING CODE. It is slow, not constant-time and lets the caller choose the
per-signature nonce k -- which is exactly the mistake it exists to demonstrate.
Never use it to protect anything. Real signing in this lab uses the `cryptography`
library; this module only produces signatures with a *chosen* k so that the
consequence of reusing k can be shown, and the results are checked with the real library.

Curve parameters: NIST P-256 (secp256r1), FIPS 186-5 / SP 800-186.
"""
import hashlib

P = 0xFFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFF
A = P - 3
N = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551
G = (0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296,
     0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5)


def _add(p1, p2):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    (x1, y1), (x2, y2) = p1, p2
    if x1 == x2 and (y1 + y2) % P == 0:
        return None
    if p1 == p2:
        lam = (3 * x1 * x1 + A) * pow(2 * y1, P - 2, P) % P
    else:
        lam = (y2 - y1) * pow(x2 - x1, P - 2, P) % P
    x3 = (lam * lam - x1 - x2) % P
    return (x3, (lam * (x1 - x3) - y1) % P)


def mul(k, pt=G):
    acc = None
    while k:
        if k & 1:
            acc = _add(acc, pt)
        pt = _add(pt, pt)
        k >>= 1
    return acc


def z(msg: bytes) -> int:
    """Message representative for ECDSA with SHA-256 on P-256 (bit lengths equal, no truncation)."""
    return int.from_bytes(hashlib.sha256(msg).digest(), "big")


def sign_with_k(d: int, msg: bytes, k: int):
    """ECDSA signature (r, s) with a caller-chosen nonce k. Deliberately unsafe."""
    r = mul(k)[0] % N
    s = pow(k, N - 2, N) * (z(msg) + r * d) % N
    if r == 0 or s == 0:
        raise ValueError("degenerate signature; choose another k")
    return r, s


def recover_key(msg1: bytes, sig1, msg2: bytes, sig2) -> int:
    """Recover the private key from two signatures that share r (i.e. the same nonce k).

    s1 - s2 = k^-1 (z1 - z2)  =>  k = (z1 - z2) / (s1 - s2);  d = (s1 k - z1) / r   (all mod n)
    """
    (r1, s1), (r2, s2) = sig1, sig2
    if r1 != r2:
        raise ValueError("signatures do not share a nonce")
    k = (z(msg1) - z(msg2)) * pow(s1 - s2, N - 2, N) % N
    return (s1 * k - z(msg1)) * pow(r1, N - 2, N) % N
