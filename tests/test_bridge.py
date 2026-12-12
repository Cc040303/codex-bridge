import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

scripts = Path(__file__).resolve().parents[1] / "codex-bridge/scripts"
sys.path.insert(0, str(scripts))
import bridge

sid = "12345678-1234-1234-1234-123456789abc"
fake = """
import json,sys,time
task = sys.stdin.buffer.read().decode('utf8')
if task == 'slow': time.sleep(8)
if task == 'fail': sys.exit(17)
print(json.dumps(dict(type='thread.started',thread_id='12345678-1234-1234-1234-123456789abc')))
print(json.dumps(dict(type='item.completed',item=dict(type='agent_message',text=json.dumps([task,sys.argv])))))
print(json.dumps(dict(type='turn.completed',usage=dict(input_tokens=11))))
"""


class Adapter(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="中文 test ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        script = self.root / "stub.py"
        script.write_text(fake)
        p = patch.object(bridge, "locate", return_value=[sys.executable, str(script)])
        p.start()
        self.addCleanup(p.stop)

    def run_task(self, mode="exec", **kwargs):
        return bridge.dispatch(mode, self.root, **kwargs)

    def test_unicode(self):
        prompt = "你好 & \n | $HOME 😃" * 5000
        r = self.run_task(prompt=prompt)
        task, argv = json.loads(r["message"])
        self.assertEqual(task, prompt)
        self.assertIn("read-only", argv)
        self.assertNotIn("--trust", argv)
        self.assertNotIn("-m", argv)
        self.assertEqual(r["usage"]["input_tokens"], 11)

    def test_resume(self):
        r = self.run_task("resume", prompt="next", session=sid, write=True)
        argv = json.loads(r["message"])[1]
        self.assertEqual(argv[-3:], ["resume",sid,"-"])
        self.assertIn("workspace-write", argv)
        self.assertFalse(self.run_task("resume", prompt="next", session="--last")["ok"])

    def test_review(self):
        for opts, flag in [({}, "--uncommitted"), ({"commit":"HEAD"}, "--commit"), ({"base":"main"}, "--base")]:
            r = self.run_task("review", **opts)
            self.assertIn(flag, json.loads(r["message"])[1])
        self.assertFalse(self.run_task("review",write=True)["ok"])

    def test_timeout(self):
        self.assertTrue(self.run_task(prompt="slow",timeout=1)["timeout"])

    def test_failure(self):
        target = self.root / "report.md"
        self.assertEqual(self.run_task(prompt="fail",output=target)["exit_code"],17)
        self.assertFalse(target.exists())
        self.assertTrue(self.run_task(prompt="ok",output=target)["ok"])
        original = target.read_bytes()
        self.assertFalse(self.run_task(prompt="other",output=target)["ok"])
        self.assertEqual(original, target.read_bytes())


if __name__ == "__main__":
    unittest.main()
