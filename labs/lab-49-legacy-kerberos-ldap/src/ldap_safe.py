"""Lab 49 — LDAP safety helpers (Chapter 18): RFC 4515 filter escaping and the unauthenticated-bind trap (RFC 4513).

Teaching code; production code uses the escaping functions of a maintained LDAP library (for example ldap3 or the JDK's
LDAP APIs with parameterised filters) and LDAPS or StartTLS for every bind.
"""

_ESCAPES = {"\\": r"\5c", "*": r"\2a", "(": r"\28", ")": r"\29", "\x00": r"\00"}


class LdapError(Exception):
    pass


def escape_filter_value(value: str) -> str:
    """RFC 4515 §3: escape the characters that would change the filter's structure."""
    return "".join(_ESCAPES.get(ch, ch) for ch in value)


def user_filter(username: str) -> str:
    return f"(&(objectClass=user)(sAMAccountName={escape_filter_value(username)}))"


def vulnerable_user_filter(username: str) -> str:
    """Deliberately vulnerable — laboratory use only: string concatenation."""
    return f"(&(objectClass=user)(sAMAccountName={username}))"


def simple_bind(directory: dict, dn: str, password: str, tls: bool) -> str:
    """Model of an application authenticating a user by binding as them."""
    if not tls:
        raise LdapError("refusing simple bind without TLS: the password would cross the network in clear")
    if password == "":
        # RFC 4513 §5.1.2: a name with an empty password is an unauthenticated bind; many servers return success.
        raise LdapError("empty password refused: it would be an unauthenticated bind, not a login")
    if directory.get(dn) != password:
        raise LdapError("invalidCredentials")
    return dn
