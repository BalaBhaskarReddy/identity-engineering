"""Mersenne Twister state recovery for Lab 37, experiment E04 (predictable tokens).

Deliberately vulnerable — laboratory use only. TEACHING CODE. Python's `random` module uses MT19937, which is designed for
simulation, not security. After observing 624 consecutive 32-bit outputs, an observer
can rebuild the generator's internal state and predict every later output -- including
"random" reset codes or session identifiers generated with it. Use the `secrets`
module (or os.urandom) for anything an attacker must not guess.
"""
import random


def _untemper(y: int) -> int:
    y ^= y >> 18
    y ^= (y << 15) & 0xEFC60000
    t = y
    for _ in range(5):
        t = y ^ ((t << 7) & 0x9D2C5680)
    y = t
    t = y
    for _ in range(2):
        t = y ^ (t >> 11)
    return t & 0xFFFFFFFF


def clone_from_outputs(outputs):
    """Return a random.Random in the same state as the generator that produced `outputs`
    (624 consecutive getrandbits(32) values)."""
    if len(outputs) != 624:
        raise ValueError("need exactly 624 consecutive 32-bit outputs")
    state = [_untemper(o) for o in outputs]
    r = random.Random()
    r.setstate((3, tuple(state + [624]), None))
    return r
