import unittest
from unittest.mock import patch
import server
class Agree:
    def score(self, _a, _h):
        return {"entailment":.95,"neutral":.04,"contradiction":.01}
class HybridGuard(unittest.TestCase):
    def test_counterclaims_do_not_get_full_confirmation(self):
        examples=(
          ("A","It is a joint exclusively between two components on the left of the framework."),
          ("B","Большая дуга соединяет две стороны конструкции."),
          ("B","Перемычка соединяет накладку с базисом; большой соединитель расположен отдельно."),
          ("B","It links the main connector to the opposite side's main connector, bypassing the occlusal rest entirely."),
          ("B","It's the attachment between the occlusal rest and the major connector, though the occlusal rest has no attachment to it."),
          ("C","На жевательной поверхности зуба держит протез от бокового смещения."),
        )
        with patch.object(server,"MODEL",Agree()):
            for s,a in examples:
                with self.subTest(a=a): self.assertNotEqual(server.review(s,a)["status"],"matched")
    def test_dangling_adjective_gets_hint(self):
        with patch.object(server,"MODEL",Agree()):
            for a in ("На этой схеме связывает окклюзионную накладку с большим","It links the occlusal rest to the major"):
                r=server.review("B",a);self.assertEqual(r["feedbackCode"],"b_main");self.assertNotEqual(r["status"],"matched")

class SecondaryFailure(unittest.TestCase):
    @unittest.skipUnless(__import__("os").getenv("RUN_LOCAL_MODEL_TESTS")=="1","requires pinned models")
    def test_secondary_failure_preserves_primary_and_explains_uncertainty(self):
        self.assertTrue(server.configure(),server.MODEL_ERROR)
        answer="На той поверхности зуба, которой жуют; работает как опора в вертикальном направлении."
        with patch.object(server.MODEL,"embedding",side_effect=OSError("simulated offline")):
            result=server.review("C",answer)
            self.assertNotEqual(result["status"],"matched")
            self.assertEqual(result["feedbackCode"],"secondary_unavailable")
            self.assertEqual(server.review("B","Перемычка соединяет накладку с большой дугой")["status"],"matched")
        self.assertEqual(server.review("C",answer)["status"],"matched")
