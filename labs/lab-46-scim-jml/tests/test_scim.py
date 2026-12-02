"""Lab 46 tests (Chapter 19): SCIM 2.0 resources, filters, PATCH, ETags, Bulk, authorization, deprovisioning and
HR-driven joiner-mover-leaver sync. Error cases assert status and scimType."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from scim_lab import ENTERPRISE, GROUP, PATCH, USER, BULK_REQ, HrSync, ScimServiceProvider  # noqa: E402

W, R = "illustrative-write-token", "illustrative-read-token"


def sp():
    revoked = []
    s = ScimServiceProvider("https://scim.app.example/v2", {W: {"scim:write"}, R: set()}, on_deprovision=revoked.append)
    return s, revoked


def user(user_name, **kw):
    return {"schemas": [USER], "userName": user_name, **kw}


class Resources(unittest.TestCase):
    def test_create_get_and_meta(self):
        s, _ = sp()
        st, u = s.handle("POST", "/Users", W, user("ada@enterprise-one.test", name={"givenName": "Ada"}))
        self.assertEqual((st, u["active"], u["meta"]["resourceType"], u["meta"]["version"]), (201, True, "User", 'W/"1"'))
        self.assertEqual(s.handle("GET", f"/Users/{u['id']}", R)[1]["userName"], "ada@enterprise-one.test")

    def test_username_uniqueness_case_insensitive(self):
        s, _ = sp()
        s.handle("POST", "/Users", W, user("ada@enterprise-one.test"))
        st, err = s.handle("POST", "/Users", W, user("ADA@enterprise-one.test"))
        self.assertEqual((st, err["scimType"]), (409, "uniqueness"))

    def test_client_cannot_set_id_or_groups(self):
        s, _ = sp()
        _, u = s.handle("POST", "/Users", W, user("bo@enterprise-one.test", id="chosen-id", groups=[{"value": "admins"}]))
        self.assertNotEqual(u["id"], "chosen-id")
        self.assertEqual(u["groups"], [])

    def test_authorization(self):
        s, _ = sp()
        self.assertEqual(s.handle("GET", "/Users", "nope")[0], 401)
        self.assertEqual(s.handle("POST", "/Users", R, user("x@e.test"))[0], 403)


class Filters(unittest.TestCase):
    def setUp(self):
        self.s, _ = sp()
        for n, fam, dept, act in [("ada@e1.test", "Lovelace", "treasury", True), ("bo@e1.test", "Brown", "risk", True),
                                  ("cy@e1.test", "Chen", "treasury", False)]:
            self.s.handle("POST", "/Users", W, {"schemas": [USER, ENTERPRISE], "userName": n, "active": act,
                                                "name": {"familyName": fam}, ENTERPRISE: {"department": dept}})

    def names(self, f):
        st, body = self.s.handle("GET", "/Users", R, query={"filter": f})
        self.assertEqual(st, 200, body)
        return sorted(r["userName"] for r in body["Resources"])

    def test_operators_and_logic(self):
        self.assertEqual(self.names('userName eq "ADA@e1.test"'), ["ada@e1.test"])
        self.assertEqual(self.names('name.familyName sw "B" or name.familyName co "hen"'), ["bo@e1.test", "cy@e1.test"])
        self.assertEqual(self.names(f'{ENTERPRISE}:department eq "treasury" and active eq true'), ["ada@e1.test"])
        self.assertEqual(self.names('not (active eq true)'), ["cy@e1.test"])
        self.assertEqual(self.names('name.familyName pr'), ["ada@e1.test", "bo@e1.test", "cy@e1.test"])

    def test_injection_attempt_is_a_literal(self):
        self.assertEqual(self.names('userName eq "x\\" or userName pr or userName eq \\"y"'), [])

    def test_invalid_filters(self):
        for f in ['userName eq', 'userName like "a"', '(userName eq "a"', 'userName eq "a" junk', 'userName eq "a" ; drop']:
            st, err = self.s.handle("GET", "/Users", R, query={"filter": f})
            self.assertEqual((st, err.get("scimType")), (400, "invalidFilter"), f)

    def test_pagination(self):
        _, body = self.s.handle("GET", "/Users", R, query={"startIndex": 2, "count": 1})
        self.assertEqual((body["totalResults"], body["startIndex"], body["itemsPerPage"]), (3, 2, 1))


class PatchAndLifecycle(unittest.TestCase):
    def test_deactivate_triggers_session_revocation(self):
        s, revoked = sp()
        _, u = s.handle("POST", "/Users", W, user("ada@e1.test"))
        st, u2 = s.handle("PATCH", f"/Users/{u['id']}", W, {"schemas": [PATCH], "Operations": [
            {"op": "replace", "path": "active", "value": False}]})
        self.assertEqual((st, u2["active"], revoked, u2["meta"]["version"]), (200, False, [u["id"]], 'W/"2"'))

    def test_stale_etag_refused(self):
        s, _ = sp()
        _, u = s.handle("POST", "/Users", W, user("ada@e1.test"))
        s.handle("PATCH", f"/Users/{u['id']}", W, {"schemas": [PATCH], "Operations": [{"op": "replace", "path": "title", "value": "Analyst"}]})
        st, _ = s.handle("PATCH", f"/Users/{u['id']}", W, {"schemas": [PATCH], "Operations": [
            {"op": "replace", "path": "title", "value": "Director"}]}, if_match=u["meta"]["version"])
        self.assertEqual(st, 412)

    def test_read_only_attributes_refused(self):
        s, _ = sp()
        _, u = s.handle("POST", "/Users", W, user("ada@e1.test"))
        st, err = s.handle("PATCH", f"/Users/{u['id']}", W, {"schemas": [PATCH], "Operations": [
            {"op": "replace", "path": "id", "value": "other"}]})
        self.assertEqual((st, err["scimType"]), (400, "mutability"))
        st, err = s.handle("PUT", f"/Users/{u['id']}", W, {**user("ada@e1.test"), "id": "other"})
        self.assertEqual((st, err["scimType"]), (400, "mutability"))

    def test_group_membership_patch_and_delete_cleanup(self):
        s, revoked = sp()
        _, u = s.handle("POST", "/Users", W, user("ada@e1.test"))
        _, g = s.handle("POST", "/Groups", W, {"schemas": [GROUP], "displayName": "treasury-approvers"})
        s.handle("PATCH", f"/Groups/{g['id']}", W, {"schemas": [PATCH], "Operations": [{"op": "add", "path": "members", "value": [{"value": u["id"]}]}]})
        self.assertEqual(s.handle("GET", f"/Users/{u['id']}", R)[1]["groups"][0]["display"], "treasury-approvers")
        self.assertEqual(s.handle("DELETE", f"/Users/{u['id']}", W)[0], 204)
        self.assertEqual((s.handle("GET", f"/Groups/{g['id']}", R)[1]["members"], revoked), ([], [u["id"]]))

    def test_member_must_exist(self):
        s, _ = sp()
        _, g = s.handle("POST", "/Groups", W, {"schemas": [GROUP], "displayName": "g"})
        st, err = s.handle("PATCH", f"/Groups/{g['id']}", W, {"schemas": [PATCH], "Operations": [
            {"op": "add", "path": "members", "value": [{"value": "ghost"}]}]})
        self.assertEqual((st, err["scimType"]), (400, "invalidValue"))


class Bulk(unittest.TestCase):
    def test_bulk_with_bulkid_reference(self):
        s, _ = sp()
        st, body = s.handle("POST", "/Bulk", W, {"schemas": [BULK_REQ], "failOnErrors": 1, "Operations": [
            {"method": "POST", "path": "/Users", "bulkId": "u1", "data": user("dee@e1.test")},
            {"method": "POST", "path": "/Groups", "bulkId": "g1",
             "data": {"schemas": [GROUP], "displayName": "risk", "members": [{"value": "bulkId:u1"}]}}]})
        self.assertEqual([o["status"] for o in body["Operations"]], ["201", "201"])
        _, groups = s.handle("GET", "/Groups", R, query={"filter": 'displayName eq "risk"'})
        self.assertEqual(len(groups["Resources"][0]["members"]), 1)

    def test_bulk_limit(self):
        s, _ = sp()
        ops = [{"method": "POST", "path": "/Users", "data": user(f"u{i}@e1.test")} for i in range(51)]
        self.assertEqual(s.handle("POST", "/Bulk", W, {"schemas": [BULK_REQ], "Operations": ops})[0], 413)


class JoinerMoverLeaver(unittest.TestCase):
    def test_jml_cycle_is_idempotent(self):
        s, revoked = sp()
        hr = [{"employeeNumber": "E100", "email": "ada@e1.test", "given": "Ada", "family": "Lovelace", "department": "treasury", "status": "active"}]
        sync = HrSync(s, W)
        self.assertEqual(sync.run(hr), [("joiner", "E100")])
        self.assertEqual(sync.run(hr), [])                                   # idempotent
        hr[0]["department"] = "risk"
        self.assertEqual(sync.run(hr), [("mover", "E100")])
        _, u = s.handle("GET", "/Users", R, query={"filter": 'externalId eq "E100"'})
        self.assertEqual([g["display"] for g in u["Resources"][0]["groups"]], ["dept-risk"])  # old access removed
        hr[0]["status"] = "terminated"
        self.assertEqual(sync.run(hr), [("leaver", "E100")])
        self.assertEqual(len(revoked), 1)
        _, u = s.handle("GET", "/Users", R, query={"filter": 'externalId eq "E100"'})
        self.assertEqual(u["Resources"][0].get("groups", []), [])           # leaver: memberships removed (Listing 19.1)
        self.assertEqual(sync.run(hr), [])


if __name__ == "__main__":
    unittest.main()
