"""Offline checks. No installed vendor CLI is contacted."""
import importlib.util
import json
from pathlib import Path
import sys
import unittest
from unittest import mock

spec = importlib.util.spec_from_file_location("team", Path(__file__).with_name("team.py"))
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)

def fake_cli():
    name = sys.argv[2]
    raw = sys.stdin.buffer.read().decode("utf-8")
    assert not list(Path.cwd().iterdir())
    if name=="agy":
        prompt = json.loads(raw)["message"]["content"]
        assert "--mode" in sys.argv and "plan" in sys.argv
    elif name=="grok":
        assert "dontAsk" in sys.argv and raw==""
        prompt = sys.argv[sys.argv.index("-p")+1]
    else:
        prompt = raw
    packet = json.loads(prompt.split("\n\n",1)[1])
    assert packet["brief"] == 'test "hello" & $input | x > y'
    if name=="codex":
        assert "read-only" in sys.argv
        assert packet["peer_reports"]=={"grok":"grok ok","agy":"agy ok","claude":"claude ok"}
    else:
        assert "peer_reports" not in packet
    if name=="agy":
        print(json.dumps({"event":"result","result":{"status":"SUCCESS","response":"agy ok"}}))
    else:
        print(name+" ok")

class Check(unittest.TestCase):
    def test_prepare_explicit_files_only(self):
        import tempfile
        with tempfile.TemporaryDirectory() as temp:
            base=Path(temp)
            (base/"lesson.py").write_text("x=7",encoding="utf-8")
            (base/".env").write_text("not-for-sharing",encoding="utf-8")
            with mock.patch.object(t,"ROOT",base):
                draft=t.prepare("plan",[base/"lesson.py"])
                self.assertEqual(draft.read_text(encoding="utf-8"),"# Project brief\n\nplan\n\n## lesson.py\nx=7")
                with self.assertRaises(ValueError):
                    t.prepare("plan",[base/".env"])

    def test_mock_transport(self):
        self.assertEqual(t.run("test")["plan"],t.DEMO["codex"])

    def test_three_then_one_with_local_test_doubles(self):
        cmds={name:[sys.executable,"-I",str(Path(__file__).resolve()),"fake",name] for name in t.ROLES}
        self.assertEqual(t.run('test "hello" & $input | x > y',cmds)["plan"],"codex ok")

    def test_reviewer_failure_prevents_synthesis(self):
        called=[]
        def stub(name,cmd,packet):
            called.append(name)
            if name=="claude":
                raise RuntimeError("test failure")
            return "ok"
        with mock.patch.object(t,"run_cli",stub):
            with self.assertRaisesRegex(RuntimeError,"No synthesis"):
                t.run("test",dict.fromkeys(t.ROLES,["dummy"]))
        self.assertNotIn("codex",called)

    def test_auth_one_shot_and_validation(self):
        req={"jsonrpc":"2.0","id":"abc","method":"SendMessage","params":{"message":{
             "role":"ROLE_USER","messageId":"m1","parts":[{"text":"hello"}]}}}
        calls=[]
        with t.worker("agy",lambda data: calls.append(data) or "ok") as (port,secret):
            card=t.request(port,t.CARD)
            self.assertNotIn(secret,json.dumps(card))
            self.assertEqual(card["supportedInterfaces"][0]["protocolVersion"],"1.0")
            with self.assertRaisesRegex(RuntimeError,"HTTP 401"):
                t.request(port,"/a2a",req,"wrong")
            self.assertIn("error",t.request(port,"/a2a",dict(req,method="other"),secret))
            self.assertEqual(t.request(port,"/a2a",req,secret)["result"]["message"]["role"],"ROLE_AGENT")
            self.assertIn("error",t.request(port,"/a2a",req,secret))
        self.assertEqual(calls,["hello"])

if __name__=="__main__":
    if sys.argv[1:2]==["fake"]:
        fake_cli()
    else:
        unittest.main()
