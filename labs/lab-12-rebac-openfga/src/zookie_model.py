"""Lab 12 - a teaching model of Zanzibar-style snapshot reads and the "new enemy" problem (Python 3.13).

This is NOT OpenFGA or Zanzibar: it is a few dozen lines that make one idea testable. ACL tuples are stored with the
revision at which they were written or deleted, and replicas may lag behind. Content (documents) lives in another
system. When content is created, the application obtains a consistency token for the current ACL revision
(Zanzibar's "zookie", SpiceDB's ZedToken) and stores it with the content; later checks on that content ask for a
snapshot at least as fresh as the token, so an ACL change made before the content was created can never be missed.
The real engine used for the authorization model itself is OpenFGA (model/ and `fga model test`).
"""
from dataclasses import dataclass, field


@dataclass
class AclStore:
    revision: int = 0
    log: list = field(default_factory=list)  # (revision, op, (object, relation, user))

    def write(self, obj: str, relation: str, user: str) -> int:
        self.revision += 1
        self.log.append((self.revision, "+", (obj, relation, user)))
        return self.revision

    def delete(self, obj: str, relation: str, user: str) -> int:
        self.revision += 1
        self.log.append((self.revision, "-", (obj, relation, user)))
        return self.revision

    def token(self) -> int:
        """Consistency token for 'everything written so far'."""
        return self.revision

    def snapshot(self, rev: int) -> set:
        live = set()
        for r, op, t in self.log:
            if r <= rev:
                (live.add if op == "+" else live.discard)(t)
        return live


@dataclass
class Replica:
    store: AclStore
    applied: int = 0  # how far this replica has caught up

    def catch_up(self, to: int | None = None):
        self.applied = self.store.revision if to is None else to

    def check_document(self, doc: dict, relation: str, user: str, at_least: int | None = None) -> bool:
        """A document inherits its folder's ACL. `at_least` is the token stored with the document."""
        if at_least is not None and at_least > self.applied:
            raise LookupError("replica older than the document's consistency token; use a fresher replica")
        return (doc["folder"], relation, user) in self.store.snapshot(self.applied)
