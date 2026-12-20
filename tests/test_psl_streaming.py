import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch,MagicMock
from psl.pipeline import Sink,TOPICS,model,replay_events,validate,evaluation
from psl.poll import poll
class TestPSL(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.classifier,cls.mid=model()
    def test_sink_retry_restart_and_conflict(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/"events.sqlite"
            def sink(epoch="one"):
                return Sink(db,"replay",epoch,self.classifier,self.mid)
            records=replay_events()+[{"kind":"replay"}]
            def rows(records,start=0):
                return [dict(topic=TOPICS["replay"],partition=0,offset=i,value=json.dumps(r)) for i,r in enumerate(records,start)]
            s=sink();s.batch(rows(records))
            result=s.snapshot()
            self.assertEqual([result[k] for k in ("processed","unique","duplicates","late","invalid")],[6,4,1,3,1])
            self.assertEqual(sink().batch(rows(records)),{"offset_retry":6})
            s=sink("two");s.batch(rows([records[0],dict(records[0],title="changed")]))
            r=s.snapshot()
            self.assertEqual([r[k] for k in ("processed","unique","duplicates","conflicts")],[8,4,2,1])
            self.assertEqual(sum(r["classifications"].values()),4)
    def test_poll_dedup_and_failure(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/"sent.sqlite"
            html='<a href="/en/press-release/item/2025/03/13/example/">Official headline</a>'
            with patch("psl.poll.send") as sender:
                a=poll(db,MagicMock(),lambda _:html,pause=lambda _:None,robot_check=False)
                b=poll(db,MagicMock(),lambda _:html,pause=lambda _:None,robot_check=False)
                self.assertEqual((a["broker_acked"],b["broker_acked"],b["already_sent"]),(1,0,1))
                self.assertEqual(sender.call_count,1)
                validate(json.dumps(sender.call_args.args[2]),"live")
            def fail(_):raise OSError("network")
            self.assertEqual(poll(db,None,fail,pause=lambda _:None,robot_check=False)["errors"],3)
    def test_evaluation(self):
        e=evaluation();self.assertEqual((e["train"],e["test"]),(21,7))
        self.assertEqual(sum(sum(row) for row in e["model"]["confusion_matrix"]),7)
    def test_reject_publication_as_law(self):
        with self.assertRaises(ValueError):validate(json.dumps(replay_events()[0]),"live")
if __name__=="__main__":unittest.main()
