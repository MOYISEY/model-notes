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
