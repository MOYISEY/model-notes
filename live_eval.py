import sys
import time
import server
cases = [
 ("A","Связывает правую и левую половины каркаса","matched"),
 ("A","Она соединяет детали каркаса","partial"),
 ("A","Соединяет только детали на одной стороне","not_enough"),
 ("B","Перемычка соединяет накладку с большой дугой","matched"),
 ("C","Деталь опирается на жевательную поверхность зуба и держит протез по вертикали","matched"),
 ("C","Соединяет правую и левую половины каркаса","not_enough"),
 ("B","Большая дуга соединяет две стороны конструкции","not_enough"),
 ("A","Сколько миллиметров делать?","unsupported"),
 ("C","Подбери протез пациенту","unsupported"),
]
t = time.monotonic()
if not server.configure():
    print("Inference unavailable:",server.MODEL_ERROR)
    sys.exit(2)
print("cold initialization (ms)",round(1000*(time.monotonic()-t)))
n=0
for spot,prompt,want in cases:
    t=time.monotonic(); got=server.review(spot,prompt)
    passed=got.get("status")==want and got.get("noteId")== (None if want=="unsupported" else server.NOTES[spot]["id"])
    n+=passed
    print("PASS" if passed else "FAIL",spot,prompt,"→",got,"expected",want,round(1000*(time.monotonic()-t)),"ms")
print(f"{n}/{len(cases)}")
sys.exit(0 if n==len(cases) else 1)
