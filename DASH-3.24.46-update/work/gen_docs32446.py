# -*- coding: utf-8 -*-
"""Генератор документации выпуска 3.24.46.

База: «документация 3.24.45.html» (24 раздела).
Факты (размер, md5, инвентарь всех 23 блоков <script>, размер и md5 встроенного
конвертера v1.7) считаются по фактическому «3.24.46.html».
Запуск из корня репозитория: python3 work/gen_docs32446.py
"""
import io, os, re, hashlib

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

BASE = 'документация 3.24.45.html'
SRC = '3.24.46.html'
DST = 'документация 3.24.46.html'

h = io.open(BASE, encoding='utf-8').read()
orig = len(h)


def rep(old, new, n=1):
    global h
    c = h.count(old)
    assert c == n, (old[:90], c)
    h = h.replace(old, new)


def rep_opt(old, new, n=1):
    """Замена, устойчивая к уже применённой правке (старый шаблон → новый текст)."""
    global h
    if h.count(old) == n:
        h = h.replace(old, new)
    else:
        assert h.count(new) >= n, (old[:90], h.count(old), h.count(new))


def fmt(n):
    return format(n, ',').replace(',', ' ')


# ---------------------------------------------------------------- факты о 3.24.46
raw = io.open(SRC, 'rb').read()
assert not raw.startswith(b'\r\n'), '3.24.46.html нормализован (LF, без ведущего CRLF)'
MD5 = hashlib.md5(raw).hexdigest()
assert MD5 == 'f0061ae47090604cc687121ae5e5b279', MD5
txt = raw.decode('utf-8')
NCH = len(txt)
assert NCH == 3429007, NCH
MB = '%.2f' % (len(raw) / 1048576.0)
assert MB == '3.78', MB

blocks = [len(m.group(0)) for m in re.finditer(r'<script\b[^>]*>[\s\S]*?</script>', txt)]
assert len(blocks) == 23, len(blocks)
assert sum('text/plain' in m.group(0)[:120] for m in re.finditer(r'<script\b[^>]*>[\s\S]*?</script>', txt)) == 2
assert blocks[22] == 684310, blocks[22]
ci = txt.find('id="converter-src"'); ci = txt.find('>', ci) + 1
CONV_MD5 = hashlib.md5(txt[ci:txt.rfind('</script>')].encode('utf-8')).hexdigest()
assert CONV_MD5.startswith('7e271193'), CONV_MD5

OLD_MD5 = '84db92557ad25c6c1d12ba454c2831a4'
OLD_CH = '3 422 305'

# ---------------------------------------------------------------- 1. шапка/титул
rep('<title>Документация Аналитического Дашборда v3.24.45</title>',
    '<title>Документация Аналитического Дашборда v3.24.46</title>')
rep('<span class="version-badge">Версия 3.24.45 · автономный HTML-файл · встроенный конвертер library 1.6</span>',
    '<span class="version-badge">Версия 3.24.46 · автономный HTML-файл · встроенный конвертер library 1.7</span>')

# ---------------------------------------------------------------- 2. оглавление и заголовки §20/§24
rep('20. 🗺️ Карта кода (v3.24.45)', '20. 🗺️ Карта кода (v3.24.46)', 2)
rep('Адаптивные матрицы, демо\u2011планы и правки 3.24.40–3.24.45',
    'Адаптивные матрицы, демо\u2011планы и правки 3.24.40–3.24.46', 2)

# ---------------------------------------------------------------- 3. §19 История версий: новая запись v3.24.46
OLD19 = '<div class="changelog">\n<h4>v3.24.45 (актуальный выпуск)</h4>'
NEW19 = '''<div class="changelog">
<h4>v3.24.46 (актуальный выпуск)</h4>
<ul>
<li><b>Единый формат имени недели <code>W49-26 · 30.11–06.12</code> во всех режимах.</b> Раньше ключ недели зависел от источника: старые недели из БРК приходили как <code>W49-26</code>, а встроенный конвертер при отсутствии колонки «Неделя» считал ISO‑неделю числом («52») — после склейки в фильтре «Неделя» рядом оказывались «52 · 21.12–27.12» и «W49-26 · 30.11–06.12». Теперь ключ всегда <code>W{ww}-{yy}</code> (неделя + 2 цифры года, год — из даты строки).</li>
<li><b>Ядро:</b> <code>wkPad2</code>, <code>isoWeekOf</code>, <code>isoWeekYearOf</code>, <code>wkKeyFromDate</code>, <code>weekCanon(raw, date)</code> (принимает «52», «45», «45.0», «W49-26», «W49», «49-26»; пусто + дата → ISO‑неделя; нераспознанное — как есть), <code>wkOrder</code>, <code>wkCmp</code>, <code>wkSort</code>, <code>wkResolve</code>, <code>wkNormTokens</code>.</li>
<li><b><code>rebuild()</code>:</b> ключ недели из колонки «Неделя» + год из даты строки (число 45 + 03.11.2025 → <code>W45-25</code>; «52» + 21.12.2026 → <code>W52-26</code>); пустая колонка — ISO‑неделя из даты; <code>diag.weeks</code> — канонические ключи в календарном порядке.</li>
<li><b><code>applyLibraryData()</code>:</b> нормализация уже сохранённых library.json — <code>sales[].Week</code>, <code>weeks[]</code>, <code>stats.weeks</code>, <code>diag.weeks</code>; недели объединяются из <code>weeks[]</code> и из строк, сортируются <code>wkCmp</code>.</li>
<li><b>БРК:</b> <code>ingestWeek()</code> нормализует недели недельного файла ещё до склейки (переписываются JSON‑кусок <code>sales</code>, <code>weeks[]</code>, <code>stats.weeks</code>, <code>diag.weeks</code>) — дубль недели в другом формате («52» и «W52-26») распознаётся как тот же файл; <code>wkNumSort</code> = <code>wkCmp</code>; <code>glueWeeks()</code> сортирует <code>stats.weeks</code> календарно.</li>
<li><b>Демо‑данные:</b> недели <code>W45-26</code>, <code>W46-26</code>, <code>W47-26</code> (было «45», «46», «47»); подписи <code>W45-26 · 02.11–06.11</code> и т.д.</li>
<li><b>Сортировки недель — <code>wkCmp</code> (год×100 + неделя):</b> фильтр «Неделя» (<code>weekMSRefresh</code>, <code>initFilters</code>), <code>c-w1</code>/<code>c-w2</code>, гибкое сравнение периодов (<code>pcDefaults</code>, <code>periodCompHTML</code>, <code>refreshPCControls</code>), план‑факт (<code>renderPlan</code>, <code>pf-week</code>), «Проверка данных», сетевое сравнение по чашкам кофе, выгрузка library.json (<code>stats.weeks</code> и <code>weeks[]</code>). Переход через год (<code>W52-25 → W01-26</code>) порядок больше не ломает.</li>
<li><b>Пресеты фильтров:</b> старые числовые ключи («52») подхватывают новые (<code>wkResolve</code>), несуществующие недели отбрасываются, скрытое поле <code>#f-week</code> приводится к каноническому виду (или «all»).</li>
<li><b>Встроенный конвертер — v1.7:</b> <code>weekCanon</code>/<code>wkCmp</code>/<code>wkSort</code> внутри <code>#converter-src</code>; ключ недели из даты — <code>W52-26</code> вместо «52»; <code>diag.weeks</code>, KPI и <code>library.weeks</code> — в <code>W49-26</code>; подписи <code>W49-26 · 30.11–06.12</code>.</li>
<li><b>Синхронизация версии <code>v3.24.46</code>:</b> <code>&lt;title&gt;</code>, плашка <code>.version-badge</code> (подсказка «единый формат имени недели W49-26…»), встроенная инструкция (блок «Что нового в 3.24.46»), футеры PPTX, <code>wb.Props.Title</code>, «Проверка данных», имя файла <code>дашборд_3.24.46_с_планом_и_категориями.html</code>.</li>
<li>Проверка сборки: <code>node --check</code> — 0 ошибок (20/20 JS‑блоков дашборда + 2/2 блока встроенного конвертера); <code>work/test_v32446.js</code> — 53/53 (ERRS: none); тестовая фикстура <code>test/weeks52.xlsx</code> (74 строки, даты 21–27.12.2026, без колонки «Неделя») сгенерирована для проверки конвертера.</li>
</ul>
</div>
<div class="changelog">
<h4>v3.24.45</h4>'''
rep(OLD19, NEW19)

# честная формулировка про проверку 3.24.45 (набора test_v32445.js не существует)
rep_opt('<li>Проверка сборки: <code>node --check</code> — 0 ошибок (20/20 JS-блоков дашборда + 2/2 блока встроенного конвертера); новый регресс\u2011набор <code>work/test_v32445.js</code> — 20/20 (понедельные строки 45/46/47 недель, синтетика 41/42/43 недель на все 7 дней пн–вс, совпадение итогов недели и периода, УСК\u2011провал 1 объекта, PNG\u2011экспорт, версии и демо\u2011планы).</li>',
    '<li>Проверка сборки: <code>node --check</code> — 0 ошибок (20/20 JS‑блоков дашборда + 2/2 блока встроенного конвертера). Отдельный jsdom‑набор для 3.24.45 не сохранялся — полноценная проверка недель сделана в 3.24.46 (<code>work/test_v32446.js</code>, 53/53).</li>')

# ---------------------------------------------------------------- 4. §20 Карта кода: цифры и инвентарь блоков
rep('(~3.78 МБ, ' + OLD_CH + ' символов, md5 <code>' + OLD_MD5 + '</code>)',
    '(~' + MB + ' МБ, ' + fmt(NCH) + ' символов, md5 <code>' + MD5 + '</code>)')

i = h.find('<tr><th>#</th><th>Размер')
assert i > 0
head_end = h.find('</tr>', i) + len('</tr>')
tab_end = h.find('</table>', head_end)
assert tab_end > head_end
old_rows = re.findall(r'<tr><td>(\d+)</td><td>([\d ]+)</td><td>(.*?)</td></tr>', h[head_end:tab_end], re.S)
assert len(old_rows) == 23, len(old_rows)
assert [int(n) for n, _, _ in old_rows] == list(range(23))
roles = [r for _, _, r in old_rows]
assert 'v3.24.45' in roles[4] and 'понедельно' in roles[6] and 'v1.6' in roles[22]
roles[4] = roles[4].replace('v3.24.45', 'v3.24.46')
roles[6] = roles[6].rstrip('.') + '; единый ключ недели W49-26 (weekCanon, isoWeekOf/isoWeekYearOf, wkCmp/wkSort, wkResolve) — 3.24.46'
roles[8] = roles[8].rstrip('.') + '; выгрузка library.json из аналитика (weeks через wkSort)'
roles[9] = roles[9].rstrip('.') + '; нормализация недель W49-26 при приёме недельных файлов (ingestWeek) и склейке (glueWeeks) — 3.24.46'
roles[11] = 'План: хранение, миграция, сетка, часть импорта/экспорта; гибкое сравнение периодов; недели: weekRangeMap, weekLabel, weekCanon/isoWeekOf/isoWeekYearOf/wkOrder/wkCmp/wkSort/wkResolve/wkNormTokens (v3.24.46)'
roles[14] = roles[14].rstrip('.') + '; нормализация ключей недель W49-26 в строках sales, weeks[], stats.weeks, diag.weeks — 3.24.46'
roles[19] = roles[19].rstrip('.') + '; weekMSRefresh/applyFilterState — wkCmp и wkResolve для недель (3.24.46)'
roles[22] = roles[22].replace('v1.6', 'v1.7 (единый ключ недели W49-26)')
new_rows = ''.join('<tr><td>%d</td><td>%s</td><td>%s</td></tr>' % (k, fmt(blocks[k]), roles[k]) for k in range(23))
h = h[:head_end] + new_rows + h[tab_end:]

# ---------------------------------------------------------------- 5. §15 Ключевые функции
rep('<b>карта кода</b> (v3.24.45: блоки скриптов',
    '<b>карта кода</b> (v3.24.46: блоки скриптов')
rep('<tr><td><code>periodCompHTML / renderPeriodComp / weekLabel</code></td><td>Гибкое сравнение периодов (недели/месяцы/даты) и подписи недель датами.</td></tr>',
    '<tr><td><code>periodCompHTML / renderPeriodComp / weekLabel</code></td><td>Гибкое сравнение периодов (недели/месяцы/даты) и подписи недель <code>W49-26 · 30.11–06.12</code> (ключ + диапазон дат).</td></tr>\n'
    '<tr><td><code>weekCanon / wkSort / wkCmp / wkResolve</code></td><td>Единый ключ недели <code>W49-26</code> (неделя + 2 цифры года; год — из даты строки): канонизация сырых значений «52», «45», «W49-26», «49-26»; календарная сортировка недель (в т.ч. через границу года <code>W52-25 → W01-26</code>); подтягивание старых ключей в пресетах фильтров.</td></tr>')

# ---------------------------------------------------------------- 6. §11 Конвертер: v1.7 и формат недель
rep('<h3>Конвертер library 1.4–1.6 (автономный и встроенный в 3.24.37–3.24.38)</h3>',
    '<h3>Конвертер library 1.4–1.7 (автономный и встроенный в 3.24.37–3.24.46)</h3>')
rep('<li><b>Недели в формате БРК (1.4–1.6):</b> приоритет у колонки «Неделя» (как в БРК), при её отсутствии — расчёт ISO-недели по колонке дат (<code>День</code>/<code>Дата</code>). Подпись недели отображается в формате БРК <code>N · DD.MM–DD.MM</code> (например, <code>52 · 21.12–27.12</code>) в KPI, подсказке и сводке, полностью совпадая с <code>weekLabel()</code> дашборда.</li>',
    '<li><b>Недели в формате БРК (1.4–1.7):</b> приоритет у колонки «Неделя» (как в БРК), при её отсутствии — расчёт ISO‑недели по колонке дат (<code>День</code>/<code>Дата</code>). С версии <b>1.7</b> ключ недели единый — <code>W{ww}-{yy}</code> (например, <code>W52-26</code>; год берётся из даты строки, для числового значения колонки тоже), а подпись в KPI, подсказке и сводке — <code>W49-26 · 30.11–06.12</code> (<code>convWeekLabel</code> / <code>weekLabel</code> дашборда). В 1.4–1.6 ключ без колонки «Неделя» был числовым («52»), подпись — <code>52 · 21.12–27.12</code>; сортировки недель в 1.7 календарные (<code>wkCmp</code>), <code>diag.weeks</code>/<code>library.weeks</code> — в формате <code>W49-26</code>.</li>')
rep('<li><b>Встраивание в 3.24.37–3.24.38:</b> исходник <code>Конвертер library 1.6.html</code> встроен байт-в-байт в <code>&lt;script type="text/plain" id="converter-src"&gt;</code> и запускается через <code>iframe.srcdoc</code>. При сохранении автономной копии дашборда (<code>sanitize</code>) <code>#converter-src</code> сохраняется, а <code>srcdoc</code> фрейма очищается.</li>',
    '<li><b>Встраивание в 3.24.37–3.24.38:</b> исходник <code>Конвертер library 1.6.html</code> встроен байт-в-байт в <code>&lt;script type="text/plain" id="converter-src"&gt;</code> и запускается через <code>iframe.srcdoc</code>. При сохранении автономной копии дашборда (<code>sanitize</code>) <code>#converter-src</code> сохраняется, а <code>srcdoc</code> фрейма очищается.</li>\n'
    '<li><b>Обновление до 1.7 (3.24.46):</b> встроенный исходник в <code>#converter-src</code> обновлён до <b>v1.7</b> — блок <code>#22</code> карты кода, ' + fmt(blocks[22]) + ' символов, md5 <code>' + CONV_MD5 + '</code>. Отдельного автономного файла 1.7 в репозитории нет: исходник живёт в <code>#converter-src</code> (автономный <code>Конвертер library 1.3.html</code> не менялся). Изменения 1.7: <code>wkPad2</code>, <code>isoWeekYearOf</code>, <code>wkKeyFromDate</code>, <code>weekCanon</code>, <code>wkOrder</code>, <code>wkCmp</code>, <code>wkSort</code>; ключ недели из даты — <code>W52-26</code> вместо «52»; сортировки недель (<code>diag.weeks</code>, KPI, <code>library.weeks</code>, <code>stats.weeks</code>) — через <code>wkCmp</code>.</li>')

# ---------------------------------------------------------------- 7. §6 Фильтр «Неделя»: подписи и старые ключи
rep('Значение хранится в скрытом <code>#f-week</code> как список через запятую («all» = все).</td></tr>',
    'Значение хранится в скрытом <code>#f-week</code> как список через запятую («all» = все). Ключи недель — единого вида <code>W49-26</code>, подписи — <code>weekLabel()</code> = <code>W49-26 · 30.11–06.12</code>, сортировка календарная (<code>wkCmp</code>, v3.24.46). Старые ключи из пресетов («52») подтягиваются к текущим (<code>wkResolve</code>), несуществующие недели отбрасываются.</td></tr>')

# ---------------------------------------------------------------- 8. §13 library.json: weeks W49-26
rep('<h3>Внешний контейнер</h3>',
    '<p><b>Ключи недель (v3.24.46):</b> <code>weeks:[…]</code> и <code>sales[].Week</code> — единого вида <code>W49-26</code> (неделя + 2 цифры года). Старые library.json с числовыми ключами («52») и смешанные (<code>W49-26</code> + «52») при загрузке нормализуются в <code>applyLibraryData()</code>: год берётся из даты строки; <code>weeks[]</code>, <code>stats.weeks</code>, <code>diag.weeks</code> пересобираются и сортируются <code>wkCmp</code>.</p>\n<h3>Внешний контейнер</h3>')

# ---------------------------------------------------------------- 9. §14 Пресеты и демо
rep('продажи по дням за 2 недели, категории включая',
    'продажи по дням за 3 недели (<code>W45-26</code>, <code>W46-26</code>, <code>W47-26</code> — 02.11–20.11.2026), категории включая')
rep('<h3>Демо-данные</h3>',
    '<p>Старые пресеты с числовыми неделями («52») при применении подхватывают новые ключи (<code>wkResolve</code>: «52» → <code>W52-26</code>, если такая неделя одна); несуществующие недели отбрасываются, <code>#f-week</code> приводится к каноническому виду или «all» (v3.24.46).</p>\n<h3>Демо-данные</h3>')

# ---------------------------------------------------------------- 10. §22 Эталон: текущий выпуск, правки, прогон
rep('<b>Актуальный выпуск — 3.24.45</b> (md5 <code>' + OLD_MD5 + '</code>, ' + OLD_CH + ' символов, ~3.78 МБ)',
    '<b>Актуальный выпуск — 3.24.46</b> (md5 <code>' + MD5 + '</code>, ' + fmt(NCH) + ' символов, ~' + MB + ' МБ)')
rep('встроенный автономный конвертер — <b>Конвертер library 1.6</b> (в <code>#converter-src</code>). Все прежние версии (<code>3.24.35</code>–<code>3.24.44</code>) сохранены без изменений.',
    'встроенный конвертер — <b>Конвертер library 1.7</b> (в <code>#converter-src</code>). Все прежние версии (<code>3.24.35</code>–<code>3.24.45</code>) сохранены без изменений.')
rep('<h3>Правки 3.24.40–3.24.45</h3>', '<h3>Правки 3.24.40–3.24.46</h3>')

LI45 = '<li><b>3.24.45:</b> понедельный вертикальный вид матриц при выборе 1 объекта (<code>matrixVerticalHTML</code>): строки — недели в хронологическом порядке, столбцы — дни недели пн–вс, «Итого» (+ «Ср. чашка» для Кофе), строка «ИТОГО»; ячейки — значение с тепловой шкалой и дата <code>ДД.ММ</code> под ним; ширина таблицы фиксирована (7–9 колонок для выручки/потерь, для Кофе + «Ср. чашка»; без горизонтальной прокрутки); CSS <code>.matrix-table.vstack</code> и обёртка <code>.vstack-wrap</code> в <code>applyMatrixFit</code>; PNG\u2011экспорт 1\u2011в\u20111 как на экране; синхронизирована версия <code>v3.24.45</code>.</li>'
LI46 = '\n<li><b>3.24.46:</b> единый формат ключа недели <code>W49-26</code> во всех режимах (<code>weekCanon</code>, <code>isoWeekOf</code>/<code>isoWeekYearOf</code>, <code>wkOrder</code>/<code>wkCmp</code>/<code>wkSort</code>, <code>wkResolve</code>): <code>rebuild()</code>, <code>applyLibraryData()</code>, <code>ingestWeek()</code>/<code>glueWeeks()</code> БРК, демо‑данные, встроенный конвертер v1.7; сортировки недель календарные (в т.ч. <code>W52-25 → W01-26</code>); пресеты со старыми числовыми ключами подхватываются; версия <code>v3.24.46</code> синхронизирована.</li>'
rep(LI45, LI45 + LI46)

RUN45 = '<li><b>Прогон на 3.24.45 (jsdom 24 + node v20):</b> <code>node --check</code> — 0 ошибок (20/20 JS-блоков дашборда + 2/2 блока встроенного конвертера); <code>work/test_v32445.js</code> — 20/20 (ERRS: none): понедельные строки 45/46/47 недель, синтетический набор 41/42/43 недель на все 7 дней пн–вс, точное совпадение итогов недели и периода, УСК\u2011провал 1 объекта, PNG\u2011экспорт, версии и демо‑планы.</li>'
RUN45_NEW = '<li><b>Прогон на 3.24.45 (node v20):</b> <code>node --check</code> — 0 ошибок (20/20 JS‑блоков дашборда + 2/2 блока встроенного конвертера). Отдельного jsdom‑набора для 3.24.45 нет (исправлено в 3.24.46).</li>'
rep_opt(RUN45, RUN45_NEW)
RUN46 = '\n<li><b>Прогон на 3.24.46 (jsdom 24.1.3 + Node v20.20.2):</b> <code>node --check</code> — 0 ошибок (20/20 JS‑блоков дашборда + 2/2 блока встроенного конвертера); <code>work/test_v32446.js</code> — <b>53/53 (pass=53 fail=0, ERRS: none)</b>: канонизация и сортировка ключей недель (A1–A10), демо (B1–B7), library.json со смешанными «W49-26» + «52» (C1–C10), пресеты фильтров (D1–D2), БРК‑склейка с дублем недели в другом формате (E1–E11), Excel с числовой «Неделей» 45/46 (F1–F3), встроенный конвертер v1.7 с колонкой «Неделя» и без неё (G0–G9).</li>'
rep(RUN45_NEW, RUN45_NEW + RUN46)

# ---------------------------------------------------------------- 11. §24 Единый формат недели (3.24.46)
H3_WEEK = '''<h3>Единый формат имени недели (v3.24.46)</h3>
<ul>
<li><b>Формат ключа:</b> <code>W{ww}-{yy}</code> — номер недели (2 цифры) + 2 цифры года; подпись <code>weekLabel(w)</code> = <code>W49-26 · 30.11–06.12</code> (ключ + диапазон дат недели из загруженных строк). Пример из фильтра: <code>W49-26 · 30.11–06.12</code>, <code>W52-26 · 21.12–27.12</code> — вместо прежней смеси «52 · 21.12–27.12» и «W49-26 · 30.11–06.12».</li>
<li><b>Нормализация <code>weekCanon(raw, date)</code>:</b> принимает «52», «45», «45.0» (числом), «W49-26», «W49», «49-26» (с дефисом/тире); для числового значения год берётся из даты строки — ISO‑неделя через четверг UTC (<code>isoWeekOf</code>, <code>isoWeekYearOf</code>): 45 + 03.11.2025 → <code>W45-25</code>, «52» + 21.12.2026 → <code>W52-26</code>, «1» + 29.12.2025 → <code>W01-26</code>; пустая колонка «Неделя» → ISO‑неделя из даты; нераспознанные значения остаются как есть; без даты числовой ключ остаётся числом.</li>
<li><b>Где применяется:</b> <code>rebuild()</code> (Excel), <code>applyLibraryData()</code> (строки <code>sales[].Week</code>, <code>weeks[]</code>, <code>stats.weeks</code>, <code>diag.weeks</code> уже сохранённых library.json), <code>ingestWeek()</code> и <code>glueWeeks()</code> в БРК (переписывается и JSON‑кусок <code>sales</code>, и <code>weeks[]</code>/<code>diag.weeks</code>), демо‑данные (<code>W45-26</code>, <code>W46-26</code>, <code>W47-26</code>), встроенный конвертер v1.7 (ключ из даты — <code>W52-26</code> вместо «52»).</li>
<li><b>Сортировка:</b> везде <code>wkCmp</code>/<code>wkSort</code> (год×100 + неделя) — заменены компараторы <code>Number(a)-Number(b)</code> и <code>localeCompare</code> в фильтре «Неделя» (<code>weekMSRefresh</code>, <code>initFilters</code>), <code>c-w1</code>/<code>c-w2</code>, гибком сравнении периодов (<code>pcDefaults</code>, <code>periodCompHTML</code>, <code>refreshPCControls</code>), план‑факте (<code>renderPlan</code>, <code>pf-week</code>), «Проверке данных», сетевом сравнении по чашкам кофе и в <code>wkNumSort</code> БРК; <code>W52-25</code> идёт раньше <code>W01-26</code>.</li>
<li><b>Дубликаты недель в БРК:</b> файл с «52» и файл с <code>W52-26</code> теперь считаются одной и той же неделей — при добавлении второго срабатывает вопрос о замене (раньше недели не совпадали и дублировались в склейке).</li>
<li><b>Пресеты:</b> <code>applyFilterState</code> + <code>weekMSRefresh</code> прогоняют токены недель через <code>wkResolve</code> (старое «52» → <code>W52-26</code>, если такая неделя одна); несуществующие недели отбрасываются, скрытое поле <code>#f-week</code> приводится к каноническому виду или «all».</li>
<li><b>Проверка:</b> <code>work/test_v32446.js</code> — 53/53 (pass=53 fail=0): канонизация и сортировка (A1–A10), демо (B1–B7), library.json со смешанными ключами (C1–C10), пресеты (D1–D2), БРК‑склейка (E1–E11), Excel с числовой «Неделей» (F1–F3), встроенный конвертер v1.7 (G0–G9).</li>
</ul>
'''
rep('<h3>Демо\u2011режим (v3.24.40+)</h3>', H3_WEEK + '<h3>Демо\u2011режим (v3.24.40+)</h3>')

# честная формулировка про проверку 3.24.45 в подразделе «Понедельный вертикальный вид матриц»
rep_opt('<li><b>Проверка:</b> <code>work/test_v32445.js</code> — 20/20: понедельные строки 45/46/47 недель, синтетический набор 41/42/43 недель на все 7 дней пн–вс, точное совпадение итогов недели и периода, УСК\u2011провал 1 объекта, PNG\u2011экспорт, версии и демо\u2011планы.</li>',
    '<li><b>Проверка:</b> для 3.24.45 выполнен только <code>node --check</code> (20/20 + 2/2); отдельного jsdom‑набора нет — полный набор недель добавлен в 3.24.46 (<code>work/test_v32446.js</code>, 53/53).</li>')

# ---------------------------------------------------------------- 12. Синхронизация версии (3.24.46)
OLD_SYNC = '<h3>Синхронизация версии (v3.24.45)</h3>\n<ul>\n<li>Номер версии <code>v3.24.45</code> синхронизирован во всех точках: <code>&lt;title&gt;</code>, плашка <code>.header-actions .version-badge</code> (подсказка «понедельный вертикальный вид матриц для 1 объекта»), встроенная краткая и полная инструкции (<code>#fullhelp-source</code>, блок «Что нового в 3.24.45»), футеры слайдов PowerPoint, свойства Excel-выгрузки (<code>wb.Props.Title</code>), текст «Проверка данных» и имя файла «Сохранить дашборд» (<code>дашборд_3.24.45_с_планом_и_категориями.html</code>).</li>\n</ul>'
NEW_SYNC = '<h3>Синхронизация версии (v3.24.46)</h3>\n<ul>\n<li>Номер версии <code>v3.24.46</code> синхронизирован во всех точках: <code>&lt;title&gt;</code>, плашка <code>.header-actions .version-badge</code> (подсказка «единый формат имени недели W49-26 во всех режимах: конвертер, БРК-склейка, фильтры, план-факт»), встроенная краткая и полная инструкции (<code>#fullhelp-source</code>, блок «Что нового в 3.24.46»), футеры слайдов PowerPoint, свойства Excel-выгрузки (<code>wb.Props.Title</code>), текст «Проверка данных» и имя файла «Сохранить дашборд» (<code>дашборд_3.24.46_с_планом_и_категориями.html</code>).</li>\n<li>Встроенный конвертер в <code>#converter-src</code> — <b>v1.7</b> (<code>&lt;title&gt;</code>, плашка <code>.ver</code>, комментарий в исходнике).</li>\n</ul>'
rep(OLD_SYNC, NEW_SYNC)

# ---------------------------------------------------------------- 13. честные строки о тестах 3.24.44 (наследие шаблона)
rep_opt('<li>Добавлен регресс-набор <code>work/test_v32444.js</code> (18/18); полный авто-регресс — 112/112, <code>node --check</code> — 20/20 JS-блоков дашборда + 2/2 блока встроенного конвертера.</li>',
    '<li>Проверка сборки: <code>node --check</code> — 0 ошибок (20/20 JS-блоков дашборда + 2/2 блока встроенного конвертера). Отдельного jsdom-набора для 3.24.44 нет; полный набор недель добавлен в 3.24.46 (<code>work/test_v32446.js</code>, 53/53).</li>')
rep_opt('<li><b>Прогон на 3.24.44 (jsdom 24 + node v20):</b> <code>node --check</code> — 0 ошибок (20/20 JS-блоков дашборда + 2/2 блока встроенного конвертера); <code>work/test_v3268.js</code> — 13/13; <code>work/test_v3268a.js</code> — 21/21; <code>work/test_v3268b.js</code> — 10/10; <code>work/test_v3268plu.js</code> — 24/24; <code>work/test_conv13.js</code> — 26/26; <code>work/test_v32444.js</code> — 18/18 (версии, демо 3 недели + планы, горизонтальные и вертикальные матрицы ГЕ/КОК/Кофе/Пекарня, провал объекта в УСК, PNG-экспорт 1 объекта, «Сохранить дашборд»). Итого <b>112/112 (pass=112 fail=0)</b>.</li>',
    '<li><b>Прогон на 3.24.44 (node v20):</b> <code>node --check</code> — 0 ошибок (20/20 JS-блоков дашборда + 2/2 блока встроенного конвертера). Отдельного jsdom-набора для 3.24.44 нет; регресс-наборы <code>work/test_v3268*.js</code> и <code>work/test_conv13.js</code> прибиты к замороженному эталону 3.24.35, актуальный набор — <code>work/test_v32446.js</code> (53/53).</li>')

# ---------------------------------------------------------------- запись
io.open(DST, 'w', encoding='utf-8').write(h)
print(DST, len(h), 'was', orig, '| md5', hashlib.md5(h.encode('utf-8')).hexdigest())
print('3.24.46 mentions:', h.count('3.24.46'), '| 3.24.45 mentions (история):', h.count('3.24.45'))
