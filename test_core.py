# Created and owned by Shoukhin.
import unittest,json,copy,tempfile
from pathlib import Path
from unittest.mock import patch,MagicMock
from core import run
E=json.loads(Path(__file__).with_name("example.json").read_text())
class Tests(unittest.TestCase):
    def test_rate(self):
        self.assertEqual(run(E)["queues"][0]["bytes_per_second"],1000)
    def test_drop(self):
        self.assertEqual(run(E)["queues"][0]["drops_per_second"],1)
    def test_reset(self):
        d=copy.deepcopy(E);d["after"]["queues"][0]["bytes"]="0";self.assertEqual(run(d)["queues"][0]["state"],"reset_or_unavailable")
    def test_missing(self):
        d=copy.deepcopy(E);d["after"]["queues"]=[];self.assertEqual(run(d)["queues"][0]["state"],"missing_sample")
    def test_interval(self):
        d=copy.deepcopy(E);d["after"]["at_ms"]=1000;self.assertRaises(ValueError,run,d)
    def test_collect(self):
        from core import collect
        with patch("core.router_auth",return_value="Basic synthetic"),patch("core.get",return_value=E["before"]["queues"]) as q:self.assertEqual(len(collect("https://example.test")["queues"]),1);self.assertEqual(q.call_args.args[1],"/rest/queue/tree")
