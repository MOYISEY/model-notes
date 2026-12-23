import unittest
import server
class CoverageGate(unittest.TestCase):
    def test_incomplete_cannot_be_fully_confirmed_even_when_model_accepts(self):
        examples=(
          ("A","It joins the pieces of the removable denture framework.","a_sides"),
          ("B","Малый соединитель примыкает к большой дуге каркаса.","b_rest"),
          ("B","The small connector attaches to the rest that sits on the occlusal surface.","b_main"),
          ("C","Its function is to give the denture vertical support when it is resting on the abutment tooth.","c_place"),
          ("B","В этой точке основная дуга соединяется с небольшим опорным элементом каркаса.","b_rest"),
          ("B","It connects some support element near the tooth to the major connector.","b_rest"),
        )
        for spot,answer,code in examples:
            with self.subTest(answer=answer):
                result=server.coverage_result(spot,answer,{"status":"matched","noteId":server.NOTES[spot]["id"]})
                self.assertEqual(result["status"],"partial")
                self.assertEqual(result["feedbackCode"],code)
    def test_correct_paraphrases_and_typos_still_have_both_required_concepts(self):
        examples=(
          ("A","Скрепляет между собой протвоположные строны каркаса протеза."),
          ("A","The metalwork on the right can be continuous with the metalwork on the left because of this piece."),
          ("B","Соеденяет оклюзионую накладку и большой соединитель."),
          ("B","This little link is how the main cross-arch piece takes in the rest as a connected part of the framework."),
          ("C","It rests on the chewng surface of the abutmnt tooth and provides vertcal support."),
          ("B","The tooth rest becomes physically joined to the main connecting section of the framework through this part."),
          ("B","It attaches the support that sits on the chewing surface of a tooth to the main cross-arch metal bar."),
          ("C","На жевательной поверхности опорного зуба лежит накладка, не дающая протезу осесть при нагрузке."),
        )
        for spot,answer in examples:
            with self.subTest(answer=answer): self.assertEqual(server.coverage(spot,answer),(True,True))
    def test_explicit_conflicts_do_not_get_full_confirmation(self):
        for spot,answer,code in [
            ("B","It joins the rest to the acrylic denture base instead of the main connector.","b_conflict"),
            ("B","Соединяет накладку с пластмассовым базисом вместо главной дуги.","b_conflict"),
            ("A","Соединяет детали только с правой стороны каркаса.","a_conflict"),
            ("A","Parts on opposite sides of the framework are connected independently, not to each other.","a_conflict"),
            ("A","Детали на противоположных сторонах не соединяются между собой.","a_conflict"),
            ("C","It sits on the gum and provides only horizontal support.","c_conflict"),
        ]:
            with self.subTest(answer=answer):
                result=server.coverage_result(spot,answer,{"status":"matched","noteId":server.NOTES[spot]["id"]})
                self.assertEqual((result["status"],result["feedbackCode"]),("not_enough",code))
        for spot,answer in [
            ("B","It connects the rest to the main connector rather than the denture base."),
            ("B","It does not connect the rest to the base instead of the main connector."),
            ("A","Not only on the right side; it joins the left and right sides."),
            ("C","It provides vertical support, not only horizontal support.")
        ]:
            self.assertIsNone(server.explicit_conflict(spot,answer))
