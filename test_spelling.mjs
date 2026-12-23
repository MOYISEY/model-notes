import assert from 'node:assert/strict';
import {spellingSuggestions as check} from './feedback.mjs';
const tests=[
 ['Соеденяет оклюзионую накладку и большой соединитель.',[['Соеденяет','Соединяет'],['оклюзионую','окклюзионную']]],
 ['It rests on the chewng surface of the abutmnt tooth and provides vertcal support.',[['chewng','chewing'],['abutmnt','abutment'],['vertcal','vertical']]],
 ['Противополжные стороны каркаса связаны.',[['Противополжные','Противоположные']]],
 ['The occlussal rest touches the main connecotr.',[['occlussal','occlusal'],['connecotr','connector']]],
 ['Опирается на жевательной поверхности опорного зуба.',[]],
 ['It connects the minor connector to the denture base.',[]],
 ['Связывает накладки с опорными зубами, а не с дугой.',[]],
 ['It does not provide vertical support.',[]],
 ['It supports a horizontal movement.',[]],
 ['Расскажите про имплантацию и пациента.',[]],
 ['Закрепляет мостик на главной дуге.',[]],
 ['СОЕДЕНЯЕТ обе половины.',[['СОЕДЕНЯЕТ','СОЕДИНЯЕТ']]],
 ['оклюзионная оклюзионная', [['оклюзионная','окклюзионная']]],
 ['<script>alert(1)</script>',[]],
 ['It is connected to the main bar.',[]],
 ['Окклюзионных накладок нет. Вертикали нет.',[]],
 ['A major connector holds the two sides together.',[]],
 ['Опорные накладки соединяются.',[]],
 ['Накладка служит опорой и не даёт протезу уйти вертикально вниз.',[]]
];
for (const [input,expected] of tests) assert.deepEqual(check(input).map(x=>[x.from,x.to]),expected,input);
console.log('OK:',tests.length,'spelling checks');
