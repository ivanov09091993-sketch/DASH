# -*- coding: utf-8 -*-
"""Генератор документации выпуска 3.24.45.

База: «документация 3.24.44.html» (сохранённая пользователем копия, 24 раздела).
Факты (размер, md5, инвентарь всех 23 блоков <script>) считаются по фактическому «3.24.45.html».
Запуск из корня репозитория: python3 work/gen_docs32445.py
"""
import io, os, re, hashlib

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

BASE = 'документация 3.24.44.html'
SRC = '3.24.45.html'
DST = 'документация 3.24.45.html'

h = io.open(BASE, encoding='utf-8').read()
orig = len(h)


def rep(old, new, n=1):
    global h
    c = h.count(old)
    assert c == n, (old[:90], c)
    h = h.replace(old, new)


def fmt(n):
    return format(n, ',').replace(',', ' ')


# ---------------------------------------------------------------- факты о 3.24.45
raw = io.open(SRC, 'rb').read()
assert not raw.startswith(b'\r\n'), '3.24.45.html нормализован (LF, без ведущего CRLF)'
MD5 = hashlib.md5(raw).hexdigest()
assert MD5 == '84db92557ad25c6c1d12ba454c2831a4', MD5
txt = raw.decode('utf-8')
NCH = len(txt)
assert NCH == 3422305, NCH
MB = '%.2f' % (len(raw) / 1048576.0)
assert MB == '3.78', MB

blocks = [len(m.group(0)) for m in re.finditer(r'<script\b[^>]*>[\s\S]*?</script>', txt)]
assert len(blocks) == 23, len(blocks)
# исполняемых JS-блоков 20, JSON 1, text/plain 2 (как и в 3.24.44)
assert sum('text/plain' in m.group(0)[:120] for m in re.finditer(r'<script\b[^>]*>[\s\S]*?</script>', txt)) == 2

OLD_MD5 = 'cc7cce260c4ca2831042e98939d12fc3'
OLD_CH = '3 419 424'
OLD_MB = '~3.77'

# ---------------------------------------------------------------- 1. шапка/титул
rep('<title>Документация Аналитического Дашборда v3.24.44</title>',
    '<title>Документация Аналитического Дашборда v3.24.45</title>')
rep('<span class="version-badge">Версия 3.24.44 · автономный HTML-файл · встроенный конвертер library 1.6</span>',
    '<span class="version-badge">Версия 3.24.45 · автономный HTML-файл · встроенный конвертер library 1.6</span>')

# ---------------------------------------------------------------- 2. оглавление и заголовки §20/§24
rep('20. 🗺️ Карта кода (v3.24.44)', '20. 🗺️ Карта кода (v3.24.45)', 2)
rep('24. 📐 Адаптивные матрицы, демо\u2011планы и правки 3.24.40–3.24.44',
    '24. 📐 Адаптивные матрицы, демо\u2011планы и правки 3.24.40–3.24.45', 2)

# ---------------------------------------------------------------- 3. §19 История версий: новая запись v3.24.45
OLD19 = '<div class="changelog">\n<h4>v3.24.44 (актуальный выпуск)</h4>'
NEW19 = '''<div class="changelog">
<h4>v3.24.45 (актуальный выпуск)</h4>
<ul>
<li><b>Понедельный вертикальный вид матриц при выборе 1 объекта</b> (<code>matrixVerticalHTML</code>): каждая строка таблицы — отдельная неделя («41 неделя», «42 неделя», …) в хронологическом порядке сверху вниз; недели сортируются по дате начала недели, поэтому переход через год (52 → 1) не ломает порядок.</li>
<li>Столбцы: <b>Неделя</b> | дни недели из выборки (<code>пн</code>–<code>вс</code>) | <b>Итого</b> (+ <b>Ср. чашка</b> для Кофе); внизу строка <b>ИТОГО</b> — суммы по каждому дню недели и за весь период.</li>
<li>В каждой ячейке дня — значение с цветовой тепловой шкалой и дата <code>ДД.ММ</code> под ним; отсутствующие дни неполной недели отмечаются прочерком «-» (<code>.vcell-empty</code>).</li>
<li>Ширина таблицы не растёт при любом числе недель: 7–9 колонок для выручки/потерь (для Кофе + колонка «Ср. чашка»), без горизонтальной прокрутки (<code>.matrix-table.vstack</code> — <code>width:100%; table-layout:fixed</code>; на экранах ≤ 900 px — <code>table-layout:auto</code>).</li>
<li>Работает во всех 7 матрицах категорий (ГЕ, КОК, Кофе, Пекарня), при провале в 1 объект в УСК (<code>renderNetwork</code>, <code>level === 'store'</code>) и в PNG‑экспорте (<code>exportMatrixToPNG</code> — выгружается 1‑в‑1 как на экране).</li>
<li>CSS: <code>.matrix-table.vstack</code> + обёртка <code>.vstack-wrap</code> в <code>applyMatrixFit()</code> (к <code>.vstack</code> режимы <code>fit-mode</code> / <code>stack-mode</code> не применяются).</li>
<li>Синхронизация версии <code>v3.24.45</code> во всех местах: <code>&lt;title&gt;</code>, плашка <code>.version-badge</code>, краткая и полная инструкции (в блоке «Что нового» — запись о 3.24.45), футеры презентации, свойства Excel (<code>wb.Props.Title</code>), «Проверка данных», имя файла «Сохранить дашборд» (<code>дашборд_3.24.45_с_планом_и_категориями.html</code>).</li>
<li>Проверка сборки: <code>node --check</code> — 0 ошибок (20/20 JS-блоков дашборда + 2/2 блока встроенного конвертера); новый регресс‑набор <code>work/test_v32445.js</code> — 20/20 (понедельные строки 45/46/47 недель, синтетика 41/42/43 недель на все 7 дней пн–вс, совпадение итогов недели и периода, УСК‑провал 1 объекта, PNG‑экспорт, версии и демо‑планы).</li>
</ul>
</div>
<div class="changelog">
<h4>v3.24.44</h4>'''
rep(OLD19, NEW19)

# ---------------------------------------------------------------- 4. §20 Карта кода: цифры и инвентарь блоков
rep('(~3.77 МБ  ' + OLD_CH + ' символов  md5 <code>' + OLD_MD5 + '</code>)',
    '(~' + MB + ' МБ, ' + fmt(NCH) + ' символов, md5 <code>' + MD5 + '</code>)')

i = h.find('<tr><th>#</th><th>Размер')
assert i > 0
head_end = h.find('</tr>', i) + len('</tr>')
tab_end = h.find('</table>', head_end)
assert tab_end > head_end
old_rows = re.findall(r'<tr><td>(\d+)</td><td>([\d ]+)</td><td>(.*?)</td></tr>', h[head_end:tab_end], re.S)
assert len(old_rows) == 23, len(old_rows)
assert [int(n) for n, _, _ in old_rows] == list(range(23))
roles = []
for idx, (_, _, role) in enumerate(old_rows):
    r = re.sub(r'  +', ', ', role)          # восстанавливаем запятые, съеденные прошлым генератором
    if idx == 4:
        r = r.replace('v3.24.44', 'v3.24.45')
    if idx == 6:
        r = r.replace('адаптивные и вертикальные матрицы', 'адаптивные и понедельно‑вертикальные матрицы')
    roles.append(r)
assert 'v3.24.45' in roles[4]
assert 'понедельно‑вертикальные' in roles[6]
new_rows = ''.join('<tr><td>%d</td><td>%s</td><td>%s</td></tr>' % (k, fmt(blocks[k]), roles[k]) for k in range(23))
h = h[:head_end] + new_rows + h[tab_end:]

# ---------------------------------------------------------------- 5. §15 Ключевые функции: заметка и строка про матрицы
rep('<div class="note">Полная <b>карта кода</b> эталона 3.24.13 (блоки скриптов, инвентарь функций, состояние, хранилища, потоки данных) — в разделе 20.</div>',
    '<div class="note">Полная <b>карта кода</b> (v3.24.45: блоки скриптов, инвентарь функций, состояние, хранилища, потоки данных) — в разделе 20.</div>')
rep('<tr><td><code>matrixTableHTML(isCups) / weekComparisonHTML(isCups)</code></td><td>Колонка «Ср. чашка» в матрице; средняя в заголовке и по объектам в сравнении недель по кофе (без дней недели).</td></tr>',
    '<tr><td><code>matrixTableHTML(isCups) / weekComparisonHTML(isCups)</code></td><td>Колонка «Ср. чашка» в матрице; средняя в заголовке и по объектам в сравнении недель по кофе (без дней недели).</td></tr>\n'
    '<tr><td><code>matrixVerticalHTML(data, type) / applyMatrixFit(root)</code></td><td>Понедельный вертикальный вид матриц при выборе одного объекта: строки — недели, столбцы — дни пн–вс, «Итого» (+ «Ср. чашка» для Кофе), строка «ИТОГО»; адаптивное сжатие широких матриц (fit-mode), stack-mode и обёртка .vstack-wrap.</td></tr>')

# ---------------------------------------------------------------- 6. §22 Эталон: текущий выпуск, правки, прогон
rep('<b>Актуальный выпуск — 3.24.44</b> (md5 <code>' + OLD_MD5 + '</code>  ' + OLD_CH + ' символов  ' + OLD_MB + ' МБ)',
    '<b>Актуальный выпуск — 3.24.45</b> (md5 <code>' + MD5 + '</code>, ' + fmt(NCH) + ' символов, ~' + MB + ' МБ)')
rep('(<code>3.24.35</code>–<code>3.24.43</code>) сохранены без изменений.',
    '(<code>3.24.35</code>–<code>3.24.44</code>) сохранены без изменений.')
rep('<h3>Правки 3.24.40–3.24.44</h3>', '<h3>Правки 3.24.40–3.24.45</h3>')

LI44 = '<li><b>3.24.44:</b> исправлена пропущенная интерполяция <code>${...}</code> во всех 7 матрицах <code>renderDetail</code>; <code>applyMatrixFit</code> не применяет <code>fit-mode</code>/<code>stack-mode</code> к <code>.vstack</code>; провал в 1 объект в УСК (<code>renderNetwork</code>, <code>level === \'store\'</code>) переведён на <code>matrixVerticalHTML</code>; в <code>exportMatrixToPNG</code> при <code>singleStore</code> строки агрегируются по объекту внутри каждого дня; полностью синхронизирована версия <code>v3.24.44</code> во всех местах.</li>'
LI45 = '\n<li><b>3.24.45:</b> понедельный вертикальный вид матриц при выборе 1 объекта (<code>matrixVerticalHTML</code>): строки — недели в хронологическом порядке, столбцы — дни недели пн–вс, «Итого» (+ «Ср. чашка» для Кофе), строка «ИТОГО»; ячейки — значение с тепловой шкалой и дата <code>ДД.ММ</code> под ним; ширина таблицы фиксирована (7–9 колонок для выручки/потерь, для Кофе + «Ср. чашка»; без горизонтальной прокрутки); CSS <code>.matrix-table.vstack</code> и обёртка <code>.vstack-wrap</code> в <code>applyMatrixFit</code>; PNG‑экспорт 1‑в‑1 как на экране; синхронизирована версия <code>v3.24.45</code>.</li>'
rep(LI44, LI44 + LI45)

RUN44_TAIL = 'Итого <b>112/112 (pass=112 fail=0)</b>.</li>'
RUN45 = '\n<li><b>Прогон на 3.24.45 (jsdom 24 + node v20):</b> <code>node --check</code> — 0 ошибок (20/20 JS-блоков дашборда + 2/2 блока встроенного конвертера); <code>work/test_v32445.js</code> — 20/20 (ERRS: none): понедельные строки 45/46/47 недель, синтетический набор 41/42/43 недель на все 7 дней пн–вс, точное совпадение итогов недели и периода, УСК‑провал 1 объекта, PNG‑экспорт, версии и демо‑планы.</li>'
rep(RUN44_TAIL, RUN44_TAIL + RUN45)

# ---------------------------------------------------------------- 7. §24 Адаптивные матрицы: понедельный вид (3.24.45)
rep('<li><b>Один объект (<code>SEL.store.size === 1</code>) в категориях:</b> во всех 7 блоках <code>renderDetail</code> (выручка/потери ГЕ, КОК, Пекарни и чашки Кофе) вызывается <code>matrixVerticalHTML(data, type)</code> — вертикальная 2‑колоночная таблица <code>.matrix-table.vstack</code> (ширина до 460 px) со строками по дням, цветовой шкалой, строкой «ИТОГО за период» и (для Кофе) строкой «Среднее в день». Горизонтальная прокрутка и сжатие колонок не требуются.</li>',
    '<li><b>Один объект (<code>SEL.store.size === 1</code>) в категориях — понедельный вид (v3.24.45):</b> во всех 7 блоках <code>renderDetail</code> (выручка/потери ГЕ, КОК, Пекарни и чашки Кофе) вызывается <code>matrixVerticalHTML(data, type)</code> — таблица <code>.matrix-table.vstack</code> в обёртке <code>.vstack-wrap</code>: <b>строки = недели</b> («41 неделя», «42 неделя», …), <b>столбцы = дни недели из выборки</b> (<code>пн</code>–<code>вс</code>), справа «Итого» (+ «Ср. чашка» для Кофе) и внизу строка <b>ИТОГО</b>. Подробности — в подразделе «Понедельный вертикальный вид матриц (v3.24.45)» ниже.</li>')
rep('<li><b>Провал в 1 объект в УСК (<code>renderNetwork</code>, <code>level === \'store\'</code>):</b> матрицы «Выручка по дням» и «Потери по дням» также строятся через <code>matrixVerticalHTML(storeData, ...)</code>. Функция <code>applyMatrixFit()</code> распознаёт класс <code>.vstack</code> и не вешает на него <code>fit-mode</code> / <code>stack-mode</code>.</li>',
    '<li><b>Провал в 1 объект в УСК (<code>renderNetwork</code>, <code>level === \'store\'</code>):</b> матрицы «Выручка по дням» и «Потери по дням» также строятся через <code>matrixVerticalHTML(storeData, ...)</code> в том же понедельном виде. Функция <code>applyMatrixFit()</code> распознаёт класс <code>.vstack</code>, добавляет обёртке <code>.vstack-wrap</code> и не вешает на неё <code>fit-mode</code> / <code>stack-mode</code>.</li>')
rep('<li><b>PNG‑экспорт и презентация:</b> в <code>exportMatrixToPNG(data, type, title, badge, ctxData)</code> при выбранном 1 объекте каждый день выводится отдельным компактным блоком, причём строки внутри дня предварительно агрегируются по объекту (устраняет дубли строк от отдельных PLU). При формировании презентации (<code>capturePanelClean</code>) захватывается весь диапазон дней активной вкладки.</li>',
    '<li><b>PNG‑экспорт и презентация:</b> в <code>exportMatrixToPNG(data, type, title, badge, ctxData)</code> при выбранном 1 объекте (<code>singleStore</code>) таблица строится тем же <code>matrixVerticalHTML(ctxRows, type)</code> — выгружается 1‑в‑1 как на экране (строки внутри дня предварительно агрегируются по объекту, без дублей от отдельных PLU). При формировании презентации (<code>capturePanelClean</code>) захватывается весь диапазон дней активной вкладки.</li>')

H3_NEW = '''<h3>Понедельный вертикальный вид матриц (v3.24.45)</h3>
<ul>
<li><b>Где работает:</b> все 7 матриц категорий в <code>renderDetail</code> (ГЕ, КОК, Кофе, Пекарня) при выбранном одном объекте (<code>SEL.store.size === 1</code>); провал в 1 объект в УСК (<code>renderNetwork</code>, <code>level === 'store'</code>); PNG‑экспорт <code>exportMatrixToPNG</code> при <code>singleStore</code> (таблица строится тем же <code>matrixVerticalHTML</code>).</li>
<li><b>Структура таблицы <code>.matrix-table.vstack</code>:</b> шапка — <code>Неделя | пн | вт | … | вс | Итого</code> (для Кофе добавляется колонка <code>Ср. чашка</code>); тело — по строке на неделю («41 неделя», «42 неделя», …; в <code>title</code> строки — диапазон дат <code>ДД.ММ–ДД.ММ</code>); подвал — строка <code>ИТОГО</code> с суммами по каждому дню недели, итогом за период и (для Кофе) средним в день.</li>
<li><b>Порядок недель:</b> хронологический — сортировка по минимальной дате недели, при равенстве — по номеру недели (<code>localeCompare</code> с <code>numeric:true</code>); переход через год (52 → 1) порядок не ломает. Если в строке нет поля <code>Week</code>, ISO‑номер вычисляется из даты (метод через четверг, UTC).</li>
<li><b>Ячейки:</b> значение дня (<code>fM</code> — ₽, <code>fN</code> — штуки/чашки) и дата <code>ДД.ММ</code> под ним (<code>.wcell-val</code>, <code>.wcell-date</code>); фон — тепловая шкала от максимума по всей таблице: выручка/чашки «красный → жёлтый → зелёный» (больше — зеленее), потери «жёлтый → красный» (больше — краснее); цвет текста выбирается по яркости фона (<code>#1f2937</code> / <code>#ffffff</code>), <code>font-weight:700</code> при значении &gt; 70 % максимума. Дни, отсутствующие в неполной неделе, выводятся прочерком «-» (<code>.vcell-empty</code>); нулевые значения — тоже «-».</li>
<li><b>Ширина:</b> не растёт при любом числе недель — 7–9 колонок для выручки/потерь (для Кофе добавляется колонка «Ср. чашка»); <code>.matrix-table.vstack{width:100%;table-layout:fixed}</code>, на экранах ≤ 900 px — <code>table-layout:auto</code>. Обёртка <code>.vstack-wrap</code> назначается в <code>applyMatrixFit()</code>, которая снимает с неё <code>fit-mode</code> / <code>stack-mode</code> и <code>--fit-days</code>.</li>
<li><b>Проверка:</b> <code>work/test_v32445.js</code> — 20/20: понедельные строки 45/46/47 недель, синтетический набор 41/42/43 недель на все 7 дней пн–вс, точное совпадение итогов недели и периода, УСК‑провал 1 объекта, PNG‑экспорт, версии и демо‑планы.</li>
</ul>
'''
rep('<h3>Демо\u2011режим (v3.24.40+)</h3>', H3_NEW + '<h3>Демо\u2011режим (v3.24.40+)</h3>')

OLD_SYNC = '<h3>Синхронизация версии (v3.24.44)</h3>\n<ul>\n<li>Номер версии <code>v3.24.44</code> синхронизирован во всех точках: <code>&lt;title&gt;</code>, плашка <code>.header-actions .version-badge</code>, встроенная краткая и полная инструкции (<code>#fullhelp-source</code>), футеры слайдов PowerPoint, свойства Excel-выгрузки (<code>wb.Props.Title</code>), текст «Проверка данных» и имя файла «Сохранить дашборд» (<code>дашборд_3.24.44_с_планом_и_категориями.html</code>).</li>\n</ul>'
NEW_SYNC = '<h3>Синхронизация версии (v3.24.45)</h3>\n<ul>\n<li>Номер версии <code>v3.24.45</code> синхронизирован во всех точках: <code>&lt;title&gt;</code>, плашка <code>.header-actions .version-badge</code> (подсказка «понедельный вертикальный вид матриц для 1 объекта»), встроенная краткая и полная инструкции (<code>#fullhelp-source</code>, блок «Что нового в 3.24.45»), футеры слайдов PowerPoint, свойства Excel-выгрузки (<code>wb.Props.Title</code>), текст «Проверка данных» и имя файла «Сохранить дашборд» (<code>дашборд_3.24.45_с_планом_и_категориями.html</code>).</li>\n</ul>'
rep(OLD_SYNC, NEW_SYNC)

# ---------------------------------------------------------------- запись
io.open(DST, 'w', encoding='utf-8').write(h)
print(DST, len(h), 'was', orig, '| md5', hashlib.md5(h.encode('utf-8')).hexdigest())
print('3.24.45 mentions:', h.count('3.24.45'), '| 3.24.44 mentions (история):', h.count('3.24.44'))
