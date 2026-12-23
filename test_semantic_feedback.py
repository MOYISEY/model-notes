"""Regression cases from the user's feedback and previously opened diagnostics."""
import os
import unittest
from unittest.mock import patch
import server

class Neutral:
    def score(self, *_):
        return {"entailment": .1, "neutral": .8, "contradiction": .1}

class Feedback(unittest.TestCase):
    def test_specific_hints_without_guessing(self):
        cases=(
            ("A","Соединяет детали каркаса.","a_sides"),
            ("B","На этой схеме связывает окклюзионную накладку с большим","b_main"),
            ("B","It links to the main bar.","b_rest"),
            ("C","Располагается на жевательной поверхности зуба.","c_support"),
            ("C","It provides vertical support.","c_place"),
            ("C","It sits on the chewing surface and provides vertical support.","both_terms_unconfirmed"),
        )
        with patch.object(server,"MODEL",Neutral()):
            for spot,answer,code in cases:
                with self.subTest(spot=spot,answer=answer):
                    result=server.review(spot,answer)
                    self.assertNotEqual(result["status"],"matched")
                    self.assertEqual(result["feedbackCode"],code)

@unittest.skipUnless(os.getenv("RUN_LOCAL_MODEL_TESTS")=="1","pinned model")
class RealFeedback(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert server.configure()
    def test_paraphrases(self):
        for spot,answer in (
            ("A","Это как перемычка между правой и левой половинами конструкции протеза."),
            ("B","The occlusal rest attaches to the main connecting part of the framework by way of this piece."),
            ("C","It sits where the abutment tooth does its chewing and gives the denture vertical support."),
        ):
            self.assertEqual(server.review(spot,answer)["status"],"matched")
    def test_same_side_denial(self):
        self.assertNotEqual(server.review("A","It connects two elements on the same side only, never across the arch.")["status"],"matched")
    def test_incomplete_user_example(self):
        result=server.review("B","На этой схеме связывает окклюзионную накладку с большим")
        self.assertNotEqual(result["status"],"matched")
        self.assertEqual(result["feedbackCode"],"b_main")
