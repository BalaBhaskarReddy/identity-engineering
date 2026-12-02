"""Lab 15 - a policy enforcement point client with explicit fail modes and a bounded decision cache (teaching code)."""
import json
import time
import urllib.error
import urllib.request
import uuid


class Pep:
    def __init__(self, pdp_base: str, token: str, fail_open_actions: frozenset = frozenset(), cache_ttl_s: float = 0.0,
                 timeout_s: float = 0.5, clock=time.monotonic):
        self.base, self.token, self.timeout = pdp_base, token, timeout_s
        self.fail_open_actions = fail_open_actions  # AP-07: explicit and per action; never for writes or payments
        self.cache_ttl, self.cache, self.clock = cache_ttl_s, {}, clock
        self.calls = 0
        self.last_request_id = None

    def _post(self, path: str, body: dict) -> dict:
        self.calls += 1
        self.last_request_id = str(uuid.uuid4())
        req = urllib.request.Request(self.base + path, data=json.dumps(body).encode(), method="POST", headers={
            "Content-Type": "application/json", "Authorization": f"Bearer {self.token}", "X-Request-ID": self.last_request_id})
        with urllib.request.urlopen(req, timeout=self.timeout) as r:
            if r.headers.get("X-Request-ID") != self.last_request_id:
                raise ValueError("PDP response does not carry our request identifier")
            body = json.loads(r.read())
            if not isinstance(body, dict):
                raise ValueError("PDP response is not a JSON object")
            return body

    def authorize(self, subject: dict, action: str, resource: dict, context: dict | None = None) -> tuple[bool, str]:
        """Returns (allowed, how): how is 'pdp', 'cache', 'fail-open' or 'fail-closed'."""
        key = json.dumps([subject, action, resource, context or {}], sort_keys=True)
        hit = self.cache.get(key)
        if hit and self.clock() - hit[1] < self.cache_ttl:
            return hit[0], "cache"
        body = {"subject": subject, "action": {"name": action}, "resource": resource}
        if context:
            body["context"] = context
        try:
            decision = self._post("/access/v1/evaluation", body).get("decision") is True
        except (urllib.error.URLError, OSError, ValueError, json.JSONDecodeError):
            if action in self.fail_open_actions:
                return True, "fail-open"
            return False, "fail-closed"
        if self.cache_ttl > 0:
            self.cache[key] = (decision, self.clock())
        return decision, "pdp"
