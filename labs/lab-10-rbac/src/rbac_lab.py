"""Lab 10 - RBAC with hierarchies and separation of duty (teaching code, Python 3.13).

Follows the component structure of the ANSI/INCITS 359 RBAC standard: Core RBAC (users, roles, permissions,
assignments, sessions), Hierarchical RBAC (general role hierarchy), Static and Dynamic Separation of Duty.
It adds two things the standard leaves to applications: a governed group-to-role mapping for IdP group claims, and an
object-level separation-of-duty check (initiator != approver) that pure RBAC cannot express.
Production systems use the IdP, IGA platform and a policy engine (Chapters 22, 26, 42), not this module.
"""
from dataclasses import dataclass, field


class RbacError(Exception):
    """Raised when an administrative or session operation violates the model."""


@dataclass(frozen=True)
class Permission:
    operation: str
    obj: str  # an object type or object identifier


@dataclass
class Session:
    user: str
    active: set = field(default_factory=set)


@dataclass(frozen=True)
class SodConstraint:
    name: str
    roles: frozenset
    n: int  # a user may hold (SSD) or activate (DSD) fewer than n roles from the set


class Rbac:
    def __init__(self):
        self.users, self.roles = set(), set()
        self.ua: dict[str, set] = {}          # user -> directly assigned roles
        self.pa: dict[str, set] = {}          # role -> permissions
        self.juniors: dict[str, set] = {}     # senior role -> immediate junior roles (senior inherits juniors)
        self.ssd: list[SodConstraint] = []
        self.dsd: list[SodConstraint] = []
        self.sessions: list[Session] = []

    # --- administration -------------------------------------------------------------------------
    def add_role(self, role: str):
        self.roles.add(role)
        self.pa.setdefault(role, set())
        self.juniors.setdefault(role, set())

    def grant(self, role: str, perm: Permission):
        self._known(role)
        self.pa[role].add(perm)

    def add_inheritance(self, senior: str, junior: str):
        self._known(senior), self._known(junior)
        if senior == junior or senior in self.closure(junior):
            raise RbacError("inheritance would create a cycle")
        self.juniors[senior].add(junior)
        try:
            for user in self.users:  # a new edge can make existing assignments violate SSD
                self._check_ssd(self.authorized_roles(user), f"inheritance {senior} > {junior}")
        except RbacError:
            self.juniors[senior].discard(junior)  # a refused edit must leave the hierarchy unchanged
            raise

    def add_ssd(self, name: str, roles: set, n: int = 2):
        c = SodConstraint(name, frozenset(roles), n)
        for user in self.users:
            if len(self.authorized_roles(user) & c.roles) >= n:
                raise RbacError(f"existing assignments of {user} already violate {name}")
        self.ssd.append(c)

    def add_dsd(self, name: str, roles: set, n: int = 2):
        self.dsd.append(SodConstraint(name, frozenset(roles), n))

    def assign(self, user: str, role: str):
        self._known(role)
        self.users.add(user)
        proposed = self.authorized_roles(user) | self.closure(role)
        self._check_ssd(proposed, f"assigning {role} to {user}")
        self.ua.setdefault(user, set()).add(role)

    def deassign(self, user: str, role: str):
        self.ua.get(user, set()).discard(role)
        for s in self.sessions:  # INCITS 359 leaves live sessions to the implementation; this lab inactivates the role
            if s.user == user:
                s.active &= self.authorized_roles(user)

    # --- review functions -------------------------------------------------------------------------
    def closure(self, role: str) -> set:
        """The role and every role it inherits from, transitively."""
        seen, stack = set(), [role]
        while stack:
            r = stack.pop()
            if r not in seen:
                seen.add(r)
                stack.extend(self.juniors.get(r, ()))
        return seen

    def authorized_roles(self, user: str) -> set:
        out = set()
        for r in self.ua.get(user, ()):
            out |= self.closure(r)
        return out

    def role_permissions(self, role: str) -> set:
        return set().union(*(self.pa[r] for r in self.closure(role)))

    # --- sessions and access checks ----------------------------------------------------------------
    def create_session(self, user: str, roles: set) -> Session:
        s = Session(user)
        self.sessions.append(s)
        for r in roles:
            self.activate(s, r)
        return s

    def activate(self, s: Session, role: str):
        if role not in self.authorized_roles(s.user):
            raise RbacError(f"{s.user} is not authorized for {role}")
        proposed = set().union(*(self.closure(r) for r in s.active | {role}))
        for c in self.dsd:
            if len(proposed & c.roles) >= c.n:
                raise RbacError(f"activating {role} violates dynamic separation of duty {c.name}")
        s.active.add(role)

    def check_access(self, s: Session, operation: str, obj: str) -> bool:
        """Default deny: permitted only if an active role (or a role it inherits) holds the permission."""
        wanted = Permission(operation, obj)
        return any(wanted in self.role_permissions(r) for r in s.active)

    # --- helpers ------------------------------------------------------------------------------------
    def _known(self, role: str):
        if role not in self.roles:
            raise RbacError(f"unknown role {role}")

    def _check_ssd(self, roles: set, what: str):
        for c in self.ssd:
            if len(roles & c.roles) >= c.n:
                raise RbacError(f"{what} violates static separation of duty {c.name}")


def roles_from_groups(group_claim: list, governed_map: dict) -> set:
    """Map IdP group identifiers (immutable IDs, not display names) to roles. Unknown groups grant nothing."""
    return {governed_map[g] for g in group_claim if g in governed_map}


def may_approve(rbac: Rbac, s: Session, payment: dict) -> tuple[bool, str]:
    """AZ-13 core: RBAC permission plus the object-level SoD that RBAC cannot express. Payment comes from the record."""
    if not rbac.check_access(s, "approve", "payment"):
        return False, "no active role grants approve on payment"
    if payment["initiator"] == s.user:
        return False, "initiator may not approve own payment (object-level separation of duty)"
    return True, "permitted by role and object-level separation of duty"


def roles_needed(branches: int, functions: int, per_branch: bool) -> int:
    """Role-explosion arithmetic: scoping roles by branch multiplies them; an attribute (branch) keeps them flat."""
    return branches * functions if per_branch else functions
