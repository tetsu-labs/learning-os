import io
import json
import os
import tempfile
import time
import unittest
import urllib.parse
import urllib.request
from pathlib import Path
from unittest.mock import patch

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient
from fastapi import FastAPI
from backend.app import chatgpt_plan as plan, glossary

class PlanTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "session.json"
        self.loc = patch.object(plan, "location", return_value=self.path)
        self.loc.start()
        self.addCleanup(self.loc.stop)
        self.addCleanup(self.temp.cleanup)
        plan.LAST_ERROR = ""
        glossary._recent.clear()

    def signed(self, nonce="n", subject="user", aud="oaiapp_test"):
        private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        jwk = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(private.public_key()))
        jwk["kid"] = "test"
        raw = jwt.encode({"iss": plan.AUTH, "aud": aud, "sub": subject,
                          "nonce": nonce, "exp": time.time()+300, "email": "test@example.invalid"},
                         private, algorithm="RS256", headers={"kid": "test"})
        return raw, {"keys": [jwk]}

    def test_identity_and_permission(self):
        raw, keys = self.signed()
        with patch.object(plan, "json_request", return_value=keys):
            self.assertEqual(plan.verify_identity(raw, "oaiapp_test", "n")["sub"], "user")
            for client, nonce in [("wrong", "n"), ("oaiapp_test", "wrong")]:
                with self.assertRaises(plan.PlanError):
                    plan.verify_identity(raw, client, nonce)
        with self.assertRaises(plan.PlanError):
            plan.apply_tokens({}, {"scope": "openid"}, initial=True)

    def test_callback_and_refresh(self):
        old = {"host_id": "urn:uuid:test"}
        plan.save(old)
        def fake(url, **kwargs):
            form = kwargs["form"]
            self.assertEqual(url, plan.TOKEN)
            self.assertEqual(form["client_id"], "oaiapp_test")
            self.assertEqual(form["resource"], plan.API)
            if form["grant_type"] == "authorization_code":
                self.assertTrue(form["code_verifier"])
                return {"scope": plan.SCOPES, "id_token": "test-id",
                        "token_type": "Bearer", "access_token": "first",
                        "refresh_token": "refresh", "expires_in": 1}
            return {"token_type": "Bearer", "access_token": "second",
                    "refresh_token": "rotated", "expires_in": 3600}
        with patch.object(plan, "json_request", side_effect=fake), patch.object(
                plan, "verify_identity", return_value={"sub":"user", "email":"test@example.invalid"}):
            result = plan.begin()
            q = {k:v[0] for k,v in urllib.parse.parse_qs(urllib.parse.urlsplit(result["url"]).query).items()}
            self.assertEqual(q["client_id"], "dynamic_agent_client")
            self.assertEqual(q["code_challenge_method"], "S256")
            self.assertNotIn("client_secret", q)
            bad = q["redirect_uri"]+"?state=wrong"
            with self.assertRaises(urllib.error.HTTPError):
                urllib.request.urlopen(bad, timeout=3)
            url = q["redirect_uri"]+"?"+urllib.parse.urlencode(
                {"state":q["state"], "code":"test", "client_id":"oaiapp_test"})
            with urllib.request.urlopen(url, timeout=4) as res:
                self.assertIn(b"ChatGPT connected", res.read())
            deadline=time.monotonic()+3
            while plan.PENDING and time.monotonic()<deadline: time.sleep(.01)
            self.assertTrue(plan.status()["connected"])
            self.assertEqual(plan.access(), "second")
            self.assertEqual(plan.load()["refresh_token"], "rotated")
            self.assertEqual(plan.load()["host_id"], old["host_id"])
            self.assertNotIn("access_token", plan.status())
            if os.name != "nt":
                self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)

    def test_inference_completion_and_limit(self):
        def stream(*events):
            return io.BytesIO(b"".join(b"data: "+json.dumps(e).encode()+b"\n\n" for e in events))
        delta={"type":"response.output_text.delta","delta":"テスト定義。"}
        done={"type":"response.completed"}
        def models(url, **kw):
            self.assertEqual(url, plan.API+"/models")
            return {"models":[{"visibility":"list","slug":"mock-instant"}]}
        def response(url, **kw):
            self.assertEqual(url, plan.API+"/responses")
            self.assertEqual(kw["token"], "oauth-only")
            self.assertEqual(kw["data"]["model"], "mock-instant")
            self.assertFalse(kw["data"]["store"])
            self.assertTrue(kw["data"]["stream"])
            self.assertNotIn("max_output_tokens", kw["data"])
            return stream(delta,done)
        with patch.object(plan, "access", return_value="oauth-only"), patch.object(plan, "json_request", side_effect=models):
            with patch.object(plan, "request", side_effect=response):
                self.assertEqual(plan.definition("OSPF","ccna"), "テスト定義。")
            with patch.object(plan, "request", return_value=stream(delta)):
                with self.assertRaises(plan.PlanError):
                    plan.definition("OSPF","ccna")
            fail={"type":"response.failed","response":{"error":{"code":"subscription_sharing_usage_limit_exceeded"}}}
            with patch.object(plan, "request", return_value=stream(delta,fail)):
                with self.assertRaises(plan.PlanError) as exc:
                    plan.definition("OSPF","ccna")
                self.assertEqual(exc.exception.status,429)

    def test_no_paid_fallback(self):
        app=FastAPI()
        app.include_router(glossary.router)
        client=TestClient(app,base_url="http://127.0.0.1:8000",client=("127.0.0.1",50000))
        headers={"X-Learning-OS-Glossary":"1","Origin":"chrome-extension://"+"a"*32}
        with patch.dict(os.environ,{"LEARNING_OS_GLOSSARY_PROVIDER":"chatgpt","OPENAI_API_KEY":"unused"}):
            with patch.object(glossary,"request_definition") as paid:
                self.assertEqual(client.post("/api/v2/glossary/define",headers=headers,json={"term":"OSPF","domain":"ccna"}).status_code,503)
                paid.assert_not_called()
            self.assertEqual(client.post("/api/v2/glossary/auth/start",headers={**headers,"Origin":"https://evil.invalid"}).status_code,403)
            with patch.object(plan,"status",return_value={"connected":True}), patch.object(plan,"definition",return_value="定義"):
                r=client.post("/api/v2/glossary/define",headers=headers,json={"term":"OSPF","domain":"ccna"})
                self.assertEqual(r.json(),{"definition":"定義","source":"ai"})
