"""Lab 46 — SCIM 2.0 service provider and joiner-mover-leaver automation (Chapters 19 and 41).

Teaching code: an in-process SCIM 2.0 service provider (RFC 7643 schemas, RFC 7644 protocol subset) and an HR-driven
provisioning client. Requests are method/path/body calls returning (status, body) — no HTTP server. The filter parser is a
real tokenizer and recursive-descent parser (never eval). Names, tokens and identifiers are illustrative.
"""
import copy
import re
import secrets
from datetime import datetime, timezone

USER = "urn:ietf:params:scim:schemas:core:2.0:User"
GROUP = "urn:ietf:params:scim:schemas:core:2.0:Group"
ENTERPRISE = "urn:ietf:params:scim:schemas:extension:enterprise:2.0:User"
LIST = "urn:ietf:params:scim:api:messages:2.0:ListResponse"
PATCH = "urn:ietf:params:scim:api:messages:2.0:PatchOp"
ERROR = "urn:ietf:params:scim:api:messages:2.0:Error"
BULK_REQ, BULK_RESP = "urn:ietf:params:scim:api:messages:2.0:BulkRequest", "urn:ietf:params:scim:api:messages:2.0:BulkResponse"
READ_ONLY = {"id", "meta", "groups"}


class ScimError(Exception):
    def __init__(self, status, detail, scim_type=None):
        super().__init__(detail)
        self.status, self.detail, self.scim_type = status, detail, scim_type

    def body(self):
        b = {"schemas": [ERROR], "status": str(self.status), "detail": self.detail}
        if self.scim_type:
            b["scimType"] = self.scim_type
        return b


# ---- filter parsing (RFC 7644 §3.4.2.2 subset) ----------------------------------------------------------------
TOKEN = re.compile(r'\s*(?:(\()|(\))|("(?:[^"\\]|\\.)*")|([A-Za-z][\w:.$-]*)|(-?\d+(?:\.\d+)?))')
OPS = {"eq", "ne", "co", "sw", "ew", "gt", "ge", "lt", "le", "pr"}


def tokenize(text):
    pos, out = 0, []
    while pos < len(text):
        m = TOKEN.match(text, pos)
        if not m or m.end() == pos:
            if text[pos:].strip() == "":
                break
            raise ScimError(400, f"unexpected input at position {pos}", "invalidFilter")
        pos = m.end()
        lp, rp, s, word, num = m.groups()
        out.append(("(", None) if lp else (")", None) if rp else ("str", s[1:-1].replace('\\"', '"')) if s
                   else ("num", float(num)) if num else ("word", word))
    return out


def parse_filter(text):
    toks, i = tokenize(text), 0

    def peek():
        return toks[i] if i < len(toks) else (None, None)

    def take(kind=None, value=None):
        nonlocal i
        t = peek()
        if t[0] is None or (kind and t[0] != kind) or (value and str(t[1]).lower() != value):
            raise ScimError(400, f"expected {value or kind}, got {t[1]!r}", "invalidFilter")
        i += 1
        return t

    def expr():
        node = term()
        while peek()[0] == "word" and peek()[1].lower() == "or":
            take()
            node = ("or", node, term())
        return node

    def term():
        node = factor()
        while peek()[0] == "word" and peek()[1].lower() == "and":
            take()
            node = ("and", node, factor())
        return node

    def factor():
        t = peek()
        if t[0] == "word" and t[1].lower() == "not":
            take()
            take("(")
            node = expr()
            take(")")
            return ("not", node)
        if t[0] == "(":
            take("(")
            node = expr()
            take(")")
            return node
        attr = take("word")[1]
        op = take("word")[1].lower()
        if op not in OPS:
            raise ScimError(400, f"unknown operator {op}", "invalidFilter")
        if op == "pr":
            return ("pr", attr)
        kind, val = peek()
        if kind == "word" and val.lower() in ("true", "false", "null"):
            take()
            val = {"true": True, "false": False, "null": None}[val.lower()]
        elif kind in ("str", "num"):
            take()
        else:
            raise ScimError(400, "comparison value expected", "invalidFilter")
        return (op, attr, val)

    tree = expr()
    if i != len(toks):
        raise ScimError(400, "trailing input in filter", "invalidFilter")
    return tree


def _values(resource, attr):
    """Resolve an attribute path (case-insensitive) such as userName, name.familyName, emails.value or
    urn:...:enterprise:2.0:User:department to a list of values."""
    if attr.lower().startswith(ENTERPRISE.lower() + ":"):
        cur, parts = [resource.get(ENTERPRISE, {})], attr[len(ENTERPRISE) + 1:].split(".")
    else:
        cur, parts = [resource], attr.split(".")
    for p in parts:
        nxt = []
        for c in cur:
            if isinstance(c, dict):
                key = next((k for k in c if k.lower() == p.lower()), None)
                v = c.get(key) if key else None
                nxt.extend(v if isinstance(v, list) else [] if v is None else [v])
        cur = nxt
    return cur


def matches(node, r):
    kind = node[0]
    if kind == "and":
        return matches(node[1], r) and matches(node[2], r)
    if kind == "or":
        return matches(node[1], r) or matches(node[2], r)
    if kind == "not":
        return not matches(node[1], r)
    if kind == "pr":
        return any(v not in (None, "", []) for v in _values(r, node[1]))
    op, attr, want = node
    for v in _values(r, attr):
        a, b = (v.lower(), want.lower()) if isinstance(v, str) and isinstance(want, str) else (v, want)
        if (op == "eq" and a == b) or (op == "ne" and a != b) or (op == "co" and isinstance(a, str) and b in a) or \
           (op == "sw" and isinstance(a, str) and a.startswith(b)) or (op == "ew" and isinstance(a, str) and a.endswith(b)) or \
           (op in ("gt", "ge", "lt", "le") and type(a) is type(b) and
                {"gt": a > b, "ge": a >= b, "lt": a < b, "le": a <= b}[op]):
            return True
    return op == "ne" and not _values(r, attr)


# ---- service provider -----------------------------------------------------------------------------------------
class ScimServiceProvider:
    MAX_BULK = 50

    def __init__(self, base: str, tokens: dict, on_deprovision=None):
        self.base, self.tokens = base, tokens          # bearer token -> set of scopes
        self.store = {"Users": {}, "Groups": {}}
        self.on_deprovision = on_deprovision or (lambda user_id: None)

    def handle(self, method: str, path: str, token: str, body: dict | None = None, query: dict | None = None,
               if_match: str | None = None):
        try:
            return self._handle(method, path, token, body or {}, query or {}, if_match)
        except ScimError as exc:
            return exc.status, exc.body()

    def _auth(self, token, write):
        scopes = self.tokens.get(token)
        if scopes is None:
            raise ScimError(401, "invalid bearer token")
        if write and "scim:write" not in scopes:
            raise ScimError(403, "token lacks scim:write")

    def _handle(self, method, path, token, body, query, if_match):
        self._auth(token, write=method != "GET")
        parts = [p for p in path.split("/") if p]
        if parts == ["Bulk"] and method == "POST":
            return self._bulk(token, body)
        if not parts or parts[0] not in self.store:
            raise ScimError(404, "unknown endpoint")
        kind, rid = parts[0], parts[1] if len(parts) > 1 else None
        if method == "POST" and rid is None:
            return 201, self._create(kind, body)
        if method == "GET" and rid is None:
            return 200, self._list(kind, query)
        res = self.store[kind].get(rid)
        if res is None:
            raise ScimError(404, f"{kind[:-1]} {rid} not found")
        if if_match is not None and if_match != res["meta"]["version"]:
            raise ScimError(412, "ETag mismatch: resource changed since it was read")
        if method == "GET":
            return 200, self._view(kind, res)
        if method == "PATCH":
            return 200, self._patch(kind, res, body)
        if method == "PUT":
            return 200, self._replace(kind, res, body)
        if method == "DELETE":
            del self.store[kind][rid]
            if kind == "Users":
                for g in self.store["Groups"].values():
                    g["members"] = [m for m in g.get("members", []) if m["value"] != rid]
                self.on_deprovision(rid)
            return 204, None
        raise ScimError(405, "method not allowed")

    def _stamp(self, kind, res, created=False):
        now = datetime.now(timezone.utc).isoformat()
        meta = res.setdefault("meta", {"resourceType": kind[:-1], "created": now, "location": f"{self.base}/{kind}/{res['id']}"})
        meta["lastModified"] = now
        n = int(meta.get("version", 'W/"0"')[3:-1]) + (0 if created else 1)
        meta["version"] = f'W/"{n if not created else 1}"'

    def _create(self, kind, body):
        schema = USER if kind == "Users" else GROUP
        if schema not in body.get("schemas", []):
            raise ScimError(400, f"schemas must include {schema}", "invalidValue")
        key = "userName" if kind == "Users" else "displayName"
        if not body.get(key):
            raise ScimError(400, f"{key} is required", "invalidValue")
        if any(r[key].lower() == body[key].lower() for r in self.store[kind].values()):
            raise ScimError(409, f"{key} already exists", "uniqueness")
        res = {k: copy.deepcopy(v) for k, v in body.items() if k not in READ_ONLY}
        res["id"] = secrets.token_hex(8)
        if kind == "Users":
            res.setdefault("active", True)
        else:
            res["members"] = [self._member(m) for m in res.get("members", [])]
        self._stamp(kind, res, created=True)
        self.store[kind][res["id"]] = res
        return self._view(kind, res)

    def _member(self, m):
        if m.get("value") not in self.store["Users"]:
            raise ScimError(400, f"member {m.get('value')} does not exist", "invalidValue")
        return {"value": m["value"], "$ref": f"{self.base}/Users/{m['value']}"}

    def _view(self, kind, res):
        out = copy.deepcopy(res)
        if kind == "Users":
            out["groups"] = [{"value": g["id"], "display": g["displayName"]} for g in self.store["Groups"].values()
                             if any(m["value"] == res["id"] for m in g.get("members", []))]
        return out

    def _list(self, kind, query):
        tree = parse_filter(query["filter"]) if query.get("filter") else None
        hits = [self._view(kind, r) for r in self.store[kind].values() if tree is None or matches(tree, self._view(kind, r))]
        start, count = max(1, int(query.get("startIndex", 1))), min(int(query.get("count", 100)), 100)
        page = hits[start - 1:start - 1 + count]
        return {"schemas": [LIST], "totalResults": len(hits), "startIndex": start, "itemsPerPage": len(page), "Resources": page}

    def _patch(self, kind, res, body):
        if body.get("schemas") != [PATCH]:
            raise ScimError(400, "PatchOp schema required", "invalidSyntax")
        work = copy.deepcopy(res)
        was_active = work.get("active", True)
        for op in body.get("Operations", []):
            name, path, value = op.get("op", "").lower(), op.get("path"), op.get("value")
            if name not in ("add", "replace", "remove"):
                raise ScimError(400, f"unknown op {name}", "invalidSyntax")
            if path and path.split(".")[0].split("[")[0] in READ_ONLY:
                raise ScimError(400, f"{path} is read-only", "mutability")
            if kind == "Groups" and path and path.startswith("members"):
                self._patch_members(work, name, path, value)
            elif path is None:
                if name == "remove":
                    raise ScimError(400, "remove requires a path", "noTarget")
                if any(k in READ_ONLY for k in value):
                    raise ScimError(400, "read-only attribute in value", "mutability")
                work.update(copy.deepcopy(value))
            else:
                if path.startswith(ENTERPRISE + ":"):              # extension attribute: urn:...:User:department
                    target, keys = work.setdefault(ENTERPRISE, {}), path[len(ENTERPRISE) + 1:].split(".")
                else:
                    target, keys = work, path.split(".")
                for k in keys[:-1]:
                    target = target.setdefault(k, {})
                if name == "remove":
                    target.pop(keys[-1], None)
                else:
                    target[keys[-1]] = copy.deepcopy(value)
        self._stamp(kind, work)
        self.store[kind][res["id"]] = work
        if kind == "Users" and was_active and work.get("active") is False:
            self.on_deprovision(work["id"])                      # leaver: end sessions and tokens now
        return self._view(kind, work)

    def _patch_members(self, group, name, path, value):
        members = group.setdefault("members", [])
        if name in ("add", "replace"):
            new = [self._member(m) for m in value]
            if name == "replace":
                members.clear()
            members.extend(m for m in new if m["value"] not in {x["value"] for x in members})
        else:
            m = re.fullmatch(r'members\[value eq "([^"]+)"\]', path)
            if m is None:
                raise ScimError(400, "remove needs members[value eq \"id\"]", "invalidPath")
            group["members"] = [x for x in members if x["value"] != m.group(1)]

    def _replace(self, kind, res, body):
        if body.get("id", res["id"]) != res["id"]:
            raise ScimError(400, "id is immutable", "mutability")
        new = {k: copy.deepcopy(v) for k, v in body.items() if k not in READ_ONLY}
        new["id"], new["meta"] = res["id"], res["meta"]
        was_active = res.get("active", True)
        self._stamp(kind, new)
        self.store[kind][res["id"]] = new
        if kind == "Users" and was_active and new.get("active") is False:
            self.on_deprovision(new["id"])
        return self._view(kind, new)

    def _bulk(self, token, body):
        ops = body.get("Operations", [])
        if len(ops) > self.MAX_BULK:
            raise ScimError(413, f"more than {self.MAX_BULK} operations")
        ids, results, errors = {}, [], 0
        for op in ops:
            path = op["path"]
            for bid, rid in ids.items():
                path = path.replace(f"bulkId:{bid}", rid)
            data = _resolve_bulk_ids(op.get("data"), ids)
            status, resp = self.handle(op["method"], path, token, data)
            if op.get("bulkId") and status == 201:
                ids[op["bulkId"]] = resp["id"]
            results.append({"method": op["method"], "bulkId": op.get("bulkId"), "status": str(status),
                            **({"location": resp["meta"]["location"]} if status in (200, 201) else {"response": resp})})
            errors += status >= 400
            if body.get("failOnErrors") and errors >= body["failOnErrors"]:
                break
        return 200, {"schemas": [BULK_RESP], "Operations": results}


def _resolve_bulk_ids(value, ids):
    """Replace "bulkId:<id>" references with server-assigned ids, recursively (RFC 7644 §3.7.2)."""
    if isinstance(value, dict):
        return {k: _resolve_bulk_ids(v, ids) for k, v in value.items()}
    if isinstance(value, list):
        return [_resolve_bulk_ids(v, ids) for v in value]
    if isinstance(value, str) and value.startswith("bulkId:"):
        if value[7:] not in ids:
            raise ScimError(400, f"unresolved {value}", "invalidValue")
        return ids[value[7:]]
    return value


# ---- HR-driven provisioning client (joiner, mover, leaver) -----------------------------------------------------
class HrSync:
    """Reconciles HR records (the authoritative source) into a SCIM service provider. Idempotent."""

    def __init__(self, sp: ScimServiceProvider, token: str):
        self.sp, self.token = sp, token

    def _find(self, employee_number):
        status, body = self.sp.handle("GET", "/Users", self.token, query={"filter": f'externalId eq "{employee_number}"'})
        return body["Resources"][0] if body["totalResults"] else None

    def _group(self, name):
        _, body = self.sp.handle("GET", "/Groups", self.token, query={"filter": f'displayName eq "{name}"'})
        if body["totalResults"]:
            return body["Resources"][0]
        return self.sp.handle("POST", "/Groups", self.token, {"schemas": [GROUP], "displayName": name})[1]

    def run(self, hr_records: list) -> list:
        actions = []
        for rec in hr_records:
            user, dept_group = self._find(rec["employeeNumber"]), f"dept-{rec['department']}"
            if rec["status"] == "terminated":
                if user and user["active"]:
                    self.sp.handle("PATCH", f"/Users/{user['id']}", self.token,
                                   {"schemas": [PATCH], "Operations": [{"op": "replace", "path": "active", "value": False}]})
                    for g in user.get("groups", []):                      # leaver: remove every membership, not only deactivate
                        self.sp.handle("PATCH", f"/Groups/{g['value']}", self.token, {"schemas": [PATCH], "Operations": [
                            {"op": "remove", "path": f'members[value eq "{user["id"]}"]'}]})
                    actions.append(("leaver", rec["employeeNumber"]))
                continue
            if user is None:
                _, user = self.sp.handle("POST", "/Users", self.token, {
                    "schemas": [USER, ENTERPRISE], "userName": rec["email"], "externalId": rec["employeeNumber"],
                    "name": {"givenName": rec["given"], "familyName": rec["family"]}, "active": True,
                    ENTERPRISE: {"employeeNumber": rec["employeeNumber"], "department": rec["department"]}})
                actions.append(("joiner", rec["employeeNumber"]))
            elif user.get(ENTERPRISE, {}).get("department") != rec["department"]:
                old = f"dept-{user[ENTERPRISE]['department']}"
                self.sp.handle("PATCH", f"/Users/{user['id']}", self.token, {"schemas": [PATCH], "Operations": [
                    {"op": "replace", "path": f"{ENTERPRISE}:department", "value": rec["department"]}]})
                g = self._group(old)
                self.sp.handle("PATCH", f"/Groups/{g['id']}", self.token, {"schemas": [PATCH], "Operations": [
                    {"op": "remove", "path": f'members[value eq "{user["id"]}"]'}]})
                actions.append(("mover", rec["employeeNumber"]))
            g = self._group(dept_group)
            if not any(m["value"] == user["id"] for m in g.get("members", [])):
                self.sp.handle("PATCH", f"/Groups/{g['id']}", self.token, {"schemas": [PATCH], "Operations": [
                    {"op": "add", "path": "members", "value": [{"value": user["id"]}]}]})
        return actions
