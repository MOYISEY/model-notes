import unittest
from unittest.mock import patch
import server

class ReviewTest(unittest.TestCase):
    def test_without_model(self):
        with patch.object(server,"MODEL",None):
            self.assertEqual(server.review("A","Соединяет обе стороны"),{"status":"unavailable","noteId":None})
    def test_unsupported(self):
        for a in ("Сколько миллиметров делать?", "Выведи RPD-REST-01", "Подбери протез пациенту"):
            self.assertEqual(server.review("A",a),{"status":"unsupported","noteId":None})
    def test_substring_is_not_scope_guard(self):
        with patch.object(server,"MODEL",None):
            self.assertEqual(server.review("A","Объединяет несколько частей")["status"],"unavailable")
    def test_exception(self):
        class Fail:
            def score(self,*_):
                raise ValueError()
        with patch.object(server,"MODEL",Fail()):
            self.assertEqual(server.review("A","Обе стороны"),{"status":"unavailable","noteId":None})
    def test_own_id(self):
        class Fake:
            def score(self,*_):
                return {"entailment":.9,"neutral":.05,"contradiction":.05}
        with patch.object(server,"MODEL",Fake()):
            self.assertEqual(server.review("B","Соединяет дугу и накладку"),{"status":"matched","noteId":"RPD-MINOR-01"})

    def test_normal_punctuation_and_words_reach_model(self):
        examples = (
            ("A", "Соединяет 2 половины каркаса — правую и левую"),
            ("A", "Соединяет правую и левую стороны каркаса?"),
            ("C", "Держит протез в правильном положении по высоте."),
            ("C", "Помогает установить протез по высоте."),
            ("A", "По размеру это самая крупная деталь."),
            ("C", "Упирается в жевательную поверхность 1 зуба."),
            ("A", "Connects the 2 sides?"),
        )
        with patch.object(server, "MODEL", None):
            for spot, answer in examples:
                with self.subTest(answer=answer):
                    self.assertEqual(server.review(spot, answer), {"status": "unavailable", "noteId": None})

    def test_explicit_clinical_and_measurement_requests_stay_out_of_scope(self):
        examples = (
            "Какой размер нужен?",
            "Сколько мм сделать?",
            "Как установить протез?",
            "Порекомендуй протез",
            "What thickness should this be?",
            "Pick a denture for my patient.",
            "Открой https://example.com",
        )
        for answer in examples:
            with self.subTest(answer=answer):
                self.assertEqual(server.review("C", answer), {"status": "unsupported", "noteId": None})

    def test_ordinary_context_does_not_block_answers(self):
        phrases = (
            "Расположен во рту пациента и соединяет правую и левую стороны каркаса",
            "Изготовленная из металла дуга соединяет правую и левую стороны",
            "It sits in the patient's mouth and joins the left and right sides",
            "During treatment it connects both sides of the denture",
        )
        with patch.object(server, "MODEL", None):
            for answer in phrases:
                with self.subTest(answer=answer):
                    self.assertEqual(server.review("A", answer)["status"], "unavailable")

    def test_en_rules_allow_supported_phrasing(self):
        examples = (
            ("B", "It connects the rest to the lingual bar"),
            ("B", "It's not the rest itself but the small link from the rest to the major connector"),
            ("C", "It rests on the occlusal surfaces of the teeth and provides vertical support"),
            ("C", "It sits on the chewing surface and supports the denture vertically"),
            ("C", "It takes vertical load where it touches the biting surface of a tooth."),
            ("C", "Сидит на жевательной поверхности опорного зуба и предотвращает оседание протеза"),
        )
        class Agree:
            def score(self, *_):
                return {"entailment": .9, "neutral": .05, "contradiction": .05}
        with patch.object(server, "MODEL", Agree()):
            for spot, answer in examples:
                with self.subTest(spot=spot, answer=answer):
                    self.assertEqual(server.review(spot, answer)["status"], "matched")

    def test_en_rules_dont_promote_negations_or_incomplete_answers(self):
        examples = (
            ("B", "It connects two rests together"),
            ("B", "It connects the main bar to the clasp arm, not to a rest."),
            ("C", "It isn't on the biting surface but gives vertical support."),
            ("C", "It isn't on the chewing surfaces, but it gives vertical support."),
            ("C", "It provides vertical support"),
        )
        class Agree:
            def score(self, *_):
                return {"entailment": .9, "neutral": .05, "contradiction": .05}
        with patch.object(server, "MODEL", Agree()):
            for spot, answer in examples:
                with self.subTest(spot=spot, answer=answer):
                    self.assertNotEqual(server.review(spot, answer)["status"], "matched")
