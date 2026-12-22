"""Specific counterclaim regressions; fake always-entailing NLI proves the rule gates."""
import unittest
from unittest.mock import patch
import server
class Agree:
    def score(self,*_):
        return {"entailment": .9, "neutral": .05, "contradiction": .05}
class GuardTests(unittest.TestCase):
    def test_false_confirmations_from_development_rejected(self):
        cases=(
            ("A","Соединяет левую и правую части каркаса. Между ними связи на самом деле нет."),
            ("B","Перемычка соединяет накладку с базисом; большой соединитель расположен отдельно."),
            ("B","Она соединяет накладку с большой дугой, однако связи с накладкой нет."),
            ("C","Расположена на жевательной поверхности зуба, обеспечивает вертикальную опору, но вертикальной опоры от неё нет."),
            ("C","It rests on the chewing surface of the tongue and provides vertical support for the denture."),
        )
        with patch.object(server,"MODEL",Agree()):
            for spot,answer in cases:
                with self.subTest(spot=spot,answer=answer):
                    self.assertNotEqual(server.review(spot,answer)["status"],"matched")
                    if spot == "B": self.assertEqual(server.review(spot,answer)["status"],"not_enough")
    def test_relevant_denials_and_competing_endpoints(self):
        # First independent set is now a known regression input for iteration 2.
        cases=(
            ("A","Соединяет правую и левую стороны каркаса? Нет, правая сторона никак не связана с левой."),
            ("B","Накладка связана с большой дугой через него. На самом деле между накладкой и дугой соединения нет."),
            ("B","It connects the major connector and the clasp, while the rest is just beside it."),
            ("C","It rests on a mucosal chewing surface rather than a tooth and provides vertical support."),
            ("C","Лежит на окклюзионной поверхности зуба и даёт вертикальную опору, хотя по вертикали опоры нет."),
        )
        with patch.object(server,"MODEL",Agree()):
            for spot,answer in cases:
                with self.subTest(spot=spot,answer=answer):
                    self.assertNotEqual(server.review(spot,answer)["status"],"matched")

    def test_supported_answers_and_denial_of_irrelevant_function_not_banned(self):
        cases=(
            ("B","Соединяет дугу и накладку"),
            ("B","Перемычка соединяет накладку с большой дугой"),
            ("C","Лежит на жевательной поверхности зуба и удерживает протез по высоте"),
            ("C","Опирается на жевательную поверхность зуба и не даёт протезу проседать"),
            ("C","It rests on the occlusal surface of the tooth and provides vertical support."),
        )
        with patch.object(server,"MODEL",Agree()):
            for spot,answer in cases:
                with self.subTest(spot=spot,answer=answer):
                    self.assertEqual(server.review(spot,answer)["status"],"matched")
if __name__=="__main__": unittest.main()
