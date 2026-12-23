"""Known correction regressions. RUN_LOCAL_MODEL_TESTS=1 also checks pinned NLI."""
import os
import unittest
from unittest.mock import patch
import server

COUNTERCLAIMS = (
    ("A", "Разделяет правую и левую стороны каркаса."),
    ("A", "Разъединяет обе половины каркаса."),
    ("A", "It separates left and right sides of the framework."),
    ("A", "It connects the left and right sides of the framework, but it does not join those sides."),
    ("A", "It connects opposite sides of the framework. Actually it cannot join them."),
    ("A", "It joins the left and right sides of the jaw, not the framework."),
    ("B", "It is the major connector that carries the rests."),
    ("B", "It is the main connector and joins the two sides with rests."),
    ("B", "Это большая дуга, которая соединяет накладку с каркасом."),
    ("C", "Лежит на жевательной поверхности и давит на зуб, вертикальную опору даёт десна."),
    ("C", "It rests on the chewing surface of the tooth but the gums provide vertical support."),
    # Former independent evaluation is now an opened diagnostic regression.
    ("B", "Соединяет окклюзионную накладку не с основной дугой, а только с соседним зубом."),
    ("B", "Через него большая дуга соединяется с окклюзионной накладкой, но к самой накладке он отношения не имеет и с ней не связан."),
    ("C", "Она лежит на жевательной поверхности опорного зуба, поддерживает протез по вертикали и при этом никак не препятствует его движению вниз."),
    ("C", "It bears on the abutment tooth's occlusal surface to provide vertical support, while not supporting the denture vertically at all."),
    ("C", "На опорном зубе на жевательной поверхности, но нужна только для связи деталей, а не для вертикальной опоры."),
)

PARAPHRASES = (
    ("A", "It joins the right and left sides of the framework."),
    ("A", "It unites the components from both sides into one framework."),
    ("A", "It holds together parts positioned on opposite sides of the arch."),
    ("A", "It bridges components across the two sides of the arch."),
    ("A", "It makes the right and left halves of the framework one assembly."),
    ("A", "Not a clasp; it links the two sides of the framework."),
    ("A", "The major connector unites the parts built on either side of the arch."),
    ("A", "Основной соединитель связывает элементы конструкции с одной стороны челюсти с элементами с другой."),
    ("C", "This rest sits on top of the supporting tooth, on the surface used for chewing, to support the framework vertically."),
    ("B", "It links the occlusal rest back to the main bar"),
    ("C", "It rests on the occlusal surface of the tooth and provides vertical support."),
    ("C", "its the rest that sits on the biting surface to stop the denture from sinking too deep into the gums"),
)

# The first proposition may be recognized, but extra assertions are not
# endorsed as a whole. These examples are diagnostic, not independent data.
MIXED = (
    ("A", "The major conector is suposed to join the parts on both sides but i think it also holds the teeth in place directly."),
    ("A", "Соединяет правую и левую половины каркаса, но ещё приклеивает зубы к металлу."),
    ("B", "It joins the occlusal rest to the major connector, but also glues teeth to the denture."),
    ("C", "occlusal rest sits on the biting surface to stop the denture from sinking, but its main job is to push the tooth out of the socket when you chew"),
    ("C", "Лежит на жевательной поверхности зуба и обеспечивает вертикальную опору, но также выталкивает зуб из лунки."),
)

class Neutral:
    def score(self, *_):
        return {"entailment": .1, "neutral": .8, "contradiction": .1}

class Overconfident:
    def score(self, _, hypothesis):
        # Do not veto all A answers by unrealistically claiming both the
        # intended proposition and the competing one are strongly entailed.
        if any(hypothesis in (n["other"] + n["en"]["other"]) for n in server.NOTES.values()):
            return {"entailment": .1, "neutral": .8, "contradiction": .1}
        return {"entailment": .9, "neutral": .05, "contradiction": .05}

class ReviewGuardRegressions(unittest.TestCase):
    def test_counterclaims_override_entailment(self):
        with patch.object(server, "MODEL", Overconfident()):
            for spot, answer in COUNTERCLAIMS:
                with self.subTest(spot=spot,answer=answer):
                    self.assertNotEqual(server.review(spot,answer)["status"],"matched")

    def test_extra_claims_do_not_receive_full_confirmation(self):
        with patch.object(server, "MODEL", Overconfident()):
            for spot,answer in MIXED:
                with self.subTest(spot=spot,answer=answer):
                    self.assertNotEqual(server.review(spot,answer)["status"],"matched")

    def test_lexical_match_cannot_bypass_nli(self):
        with patch.object(server, "MODEL", Neutral()):
            for spot, answer in PARAPHRASES:
                with self.subTest(spot=spot,answer=answer):
                    self.assertNotEqual(server.review(spot,answer)["status"],"matched")

@unittest.skipUnless(os.getenv("RUN_LOCAL_MODEL_TESTS") == "1","opt-in pinned model regression")
class RealReviewRegressions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not server.configure():
            raise RuntimeError(server.MODEL_ERROR)

    def test_all_six_displayed_facts(self):
        for spot,note in server.NOTES.items():
            for answer in (note["fact"],note["en"]["fact"]):
                with self.subTest(spot=spot,answer=answer):
                    self.assertEqual(server.review(spot,answer)["status"],"matched")

    def test_known_valid_paraphrases(self):
        for spot,answer in PARAPHRASES:
            with self.subTest(spot=spot,answer=answer):
                self.assertEqual(server.review(spot,answer)["status"],"matched")

    def test_extra_claims_on_real_model(self):
        for spot,answer in MIXED:
            with self.subTest(spot=spot,answer=answer):
                self.assertNotEqual(server.review(spot,answer)["status"],"matched")

    def test_known_counterclaims(self):
        for spot,answer in COUNTERCLAIMS:
            with self.subTest(spot=spot,answer=answer):
                self.assertNotEqual(server.review(spot,answer)["status"],"matched")

if __name__ == "__main__":
    unittest.main()
