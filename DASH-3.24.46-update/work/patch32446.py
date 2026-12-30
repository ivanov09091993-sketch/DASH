# -*- coding: utf-8 -*-
# 3.24.45 -> 3.24.46 : единый формат имени недели «W49-26 · 30.11–06.12»
# 1) ядро: weekCanon / isoWeekOf / isoWeekYearOf / wkCmp / wkSort / wkResolve / wkNormTokens;
# 2) rebuild дашборда: ключ недели строится как W{ww}-{yy} (число из колонки + год из даты строки);
# 3) applyLibraryData: нормализация старых library.json (строки sales, weeks[], stats.weeks, diag.weeks);
# 4) демо-данные: '45','46','47' -> 'W45-26','W46-26','W47-26';
# 5) сортировки недель: везде wkCmp (календарный порядок, в т.ч. через границу года);
# 6) режим БРК: ingestWeek нормализует недели входного файла, wkNumSort = wkCmp, stats.weeks по календарю;
# 7) пресеты фильтров: старые ключи недель («45») подтягиваются к текущим (wkResolve);
# 8) встроенный конвертер: v1.7 — ключ недели из даты = W{ww}-{yy} (было числовое «52»), сортировки convWkCmp;
# 9) версия 3.24.46, «Что нового в 3.24.46».
SRC = '3.24.45.html'
DST = '3.24.46.html'
h = open(SRC, encoding='utf-8').read()
orig = len(h)


def rep(old, new, n=1):
    global h
    c = h.count(old)
    assert c == n, (c, n, old[:90])
    h = h.replace(old, new)


# ---------- 1. ядро: хелперы недель ----------
CORE = r"""/* ---------- v3.24.46: единый формат ключа недели «W49-26» (неделя + 2 цифры года) ---------- */
function wkPad2(n){n=+n;return (n<10?'0':'')+n;}
function isoWeekOf(d){const t=new Date(Date.UTC(d.getFullYear(),d.getMonth(),d.getDate()));const day=(t.getUTCDay()+6)%7;t.setUTCDate(t.getUTCDate()-day+3);const first=new Date(Date.UTC(t.getUTCFullYear(),0,4));const fd=(first.getUTCDay()+6)%7;first.setUTCDate(first.getUTCDate()-fd+3);return 1+Math.round((t-first)/604800000);}
function isoWeekYearOf(d){const t=new Date(Date.UTC(d.getFullYear(),d.getMonth(),d.getDate()));const day=(t.getUTCDay()+6)%7;t.setUTCDate(t.getUTCDate()-day+3);return t.getUTCFullYear();}
function wkKeyFromDate(d){if(!d||isNaN(d))return null;return 'W'+wkPad2(isoWeekOf(d))+'-'+wkPad2(isoWeekYearOf(d)%100);}
function weekCanon(raw,date){
  let r=(raw===null||raw===undefined)?'':String(raw).replace(/\u00A0/g,' ').trim();
  let d=null;if(date){d=(date instanceof Date)?date:new Date(date);if(isNaN(d))d=null;}
  if(!r)return d?wkKeyFromDate(d):null;
  let wk=null,yy=null,m;
  if((m=/^W\s*(\d{1,2})(?:\s*[-\u2013\u2014]\s*(\d{2,4}))?$/i.exec(r))){wk=+m[1];if(m[2])yy=(+m[2])%100;}
  else if((m=/^(\d{1,2})\s*[-\u2013\u2014]\s*(\d{2,4})$/.exec(r))){wk=+m[1];yy=(+m[2])%100;}
  else if(/^\d{1,2}(?:\.0+)?$/.test(r)){wk=Math.round(+r);}
  if(wk===null||!(wk>=1&&wk<=53))return r;
  if(yy===null){if(!d)return r;yy=isoWeekYearOf(d)%100;}
  return 'W'+wkPad2(wk)+'-'+wkPad2(yy);
}
function wkOrder(w){const m=/^W(\d{1,2})-(\d{2})$/i.exec(String(w));if(m)return (+m[2])*100+(+m[1]);const s=String(w).trim(),n=Number(s);return (s!==''&&isFinite(n))?n:null;}
function wkCmp(a,b){const na=wkOrder(a),nb=wkOrder(b);if(na!==null&&nb!==null)return na-nb;if(na!==null)return -1;if(nb!==null)return 1;return String(a).localeCompare(String(b),'ru');}
function wkSort(arr){return (arr||[]).slice().sort(wkCmp);}
function wkResolve(w){const s=String(w);if(typeof S==='undefined'||!S||!S.weeks||!S.weeks.has)return s;if(S.weeks.has(s))return s;const c=weekCanon(s,null);if(c&&S.weeks.has(c))return c;let n=null;const m=/^W(\d{1,2})(?:-(\d{2}))?$/i.exec(s);if(m)n=+m[1];else if(/^\d{1,2}(\.0+)?$/.test(s))n=+s;if(n!==null){const hits=[...S.weeks].filter(x=>{const o=/^W(\d{1,2})-(\d{2})$/i.exec(String(x));return o?(+o[1]===n):(Number(x)===n);});if(hits.length===1)return hits[0];}return s;}
function wkNormTokens(v){if(v==null||v===''||v==='all')return v;return String(v).split(',').map(wkResolve).join(',');}
"""
rep("function weekRangeMap(){", CORE + "function weekRangeMap(){")

# ---------- 2. rebuild: ключ недели ----------
rep(
    "const week=weekRaw!==undefined&&weekRaw!==null&&weekRaw!==''?normKey(weekRaw):null;\n    if(week)S.weeks.add(week);",
    "const week=weekCanon(weekRaw!==undefined&&weekRaw!==null&&weekRaw!==''?normKey(weekRaw):null, date);\n    if(week)S.weeks.add(week);"
)

# ---------- 3. applyLibraryData: нормализация ----------
NORM_LIB = """    /* v3.24.46: ключи недель приводятся к единому виду W49-26 (старые «45»/«52» и «W49-26» → один формат) */
    (function(){
      var wd={},wm={};
      library.sales.forEach(function(r){if(r&&r.Week!=null&&r.Week!==''){var k=String(r.Week);if(wd[k]===undefined&&r.Date&&!(r.Date instanceof Date&&isNaN(r.Date)))wd[k]=r.Date;}});
      var fixKey=function(k){if(!(k in wm)){var d=wd[k];if(d&&!(d instanceof Date))d=new Date(d);if(d&&isNaN(d))d=null;wm[k]=weekCanon(k,d||null)||k;}return wm[k];};
      library.sales.forEach(function(r){if(r&&r.Week!=null&&r.Week!==''){var k=String(r.Week);r.Week=(k in wm)?wm[k]:fixKey(k);}});
      var allW={};
      (library.weeks||[]).forEach(function(w){if(w!=null&&w!=='')allW[fixKey(String(w))]=1;});
      library.sales.forEach(function(r){if(r&&r.Week!=null&&r.Week!=='')allW[String(r.Week)]=1;});
      library.weeks=Object.keys(allW).sort(wkCmp);
      if(library.stats&&Array.isArray(library.stats.weeks))library.stats.weeks=library.weeks.slice();
      if(library.diag&&Array.isArray(library.diag.weeks))library.diag.weeks=wkSort([...new Set(library.diag.weeks.map(function(w){return fixKey(String(w));}))]);
    })();
"""
rep(
    "window.applyLibraryData=function(library){\n    library.sales.forEach(function(r){if(r.Date&&typeof r.Date==='string')r.Date=new Date(r.Date);});\n    S.sales=library.sales;S.tu=library.tu;S.cluster=library.cluster||[];S.weeks=new Set(library.weeks||[]);",
    "window.applyLibraryData=function(library){\n    library.sales.forEach(function(r){if(r.Date&&typeof r.Date==='string')r.Date=new Date(r.Date);});\n" + NORM_LIB + "    S.sales=library.sales;S.tu=library.tu;S.cluster=library.cluster||[];S.weeks=new Set(library.weeks||[]);"
)

# ---------- 4. демо ----------
rep(
    "  const weekDates={\n    '45':['2026-11-02','2026-11-03','2026-11-04','2026-11-05','2026-11-06'],\n    '46':['2026-11-09','2026-11-10','2026-11-11','2026-11-12','2026-11-13'],\n    '47':['2026-11-16','2026-11-17','2026-11-18','2026-11-19','2026-11-20']\n  };",
    "  const weekDates={\n    'W45-26':['2026-11-02','2026-11-03','2026-11-04','2026-11-05','2026-11-06'],\n    'W46-26':['2026-11-09','2026-11-10','2026-11-11','2026-11-12','2026-11-13'],\n    'W47-26':['2026-11-16','2026-11-17','2026-11-18','2026-11-19','2026-11-20']\n  };"
)

# ---------- 5. сортировки недель (дашборд) ----------
# diag.weeks (rebuild) — одинаковый сниппет в дашборде и в конвертере (2 места)
rep(
    "diag.weeks=[...S.weeks].sort((a,b)=>{const na=Number(a),nb=Number(b);return (!isNaN(na)&&!isNaN(nb))?na-nb:String(a).localeCompare(String(b),'ru')});",
    "diag.weeks=[...S.weeks].sort(wkCmp);",
    2
)
# выгрузка library из просмотрщика
rep(
    "weeks: [...S.weeks].sort(),totalCluster: S.cluster.length},sales: S.sales,tu: S.tu,cluster: S.cluster,weeks: [...S.weeks],diag: S.diag||null,rowLimits: S.rowLimits||{},catMap: CAT_MAP,plan: S.plan||{}};",
    "weeks: wkSort([...S.weeks]),totalCluster: S.cluster.length},sales: S.sales,tu: S.tu,cluster: S.cluster,weeks: wkSort([...S.weeks]),diag: S.diag||null,rowLimits: S.rowLimits||{},catMap: CAT_MAP,plan: S.plan||{}};"
)
# выгрузка library из аналитика (БРК-вкладка/кнопка library)
rep(
    "weeks:[...S.weeks].sort(),totalCluster:S.cluster.length},sales:S.sales,tu:S.tu,cluster:S.cluster,weeks:[...S.weeks],diag:S.diag||null,rowLimits:S.rowLimits||{},catMap:CAT_MAP};",
    "weeks:wkSort([...S.weeks]),totalCluster:S.cluster.length},sales:S.sales,tu:S.tu,cluster:S.cluster,weeks:wkSort([...S.weeks]),diag:S.diag||null,rowLimits:S.rowLimits||{},catMap:CAT_MAP};"
)
# гибкое сравнение периодов
rep("function pcDefaults(){\n  const ws=[...S.weeks].sort();\n", "function pcDefaults(){\n  const ws=wkSort([...S.weeks]);\n")
rep("const ws=[...S.weeks].sort();const ms=dataMonths();", "const ws=wkSort([...S.weeks]);const ms=dataMonths();")
rep("var ws=[...S.weeks].sort();var ms=dataMonths();", "var ws=wkSort([...S.weeks]);var ms=dataMonths();")
# план-факт: селект недели
rep("  const weeks=[...S.weeks].sort();\n  let week=pfVal('pf-week');", "  const weeks=wkSort([...S.weeks]);\n  let week=pfVal('pf-week');")
# фильтры
rep(
    "const weeks=Array.from(S.weeks).sort((a,b)=>{const na=Number(a),nb=Number(b);return (!isNaN(na)&&!isNaN(nb))?na-nb:String(a).localeCompare(String(b),'ru')});",
    "const weeks=Array.from(S.weeks).sort(wkCmp);"
)
rep(
    "var weeks=Array.from(S.weeks||[]).sort(function(a,b){var na=Number(a),nb=Number(b);return (!isNaN(na)&&!isNaN(nb))?na-nb:String(a).localeCompare(String(b),'ru');});",
    "var weeks=Array.from(S.weeks||[]).sort(wkCmp);"
)
# проверка данных: последние 2 недели
rep(
    "const weeks=Object.keys(byWeek).sort((a,b)=>{const na=Number(a),nb=Number(b);return(!isNaN(na)&&!isNaN(nb))?na-nb:String(a).localeCompare(String(b),'ru')});",
    "const weeks=Object.keys(byWeek).sort(wkCmp);"
)
# сетевое сравнение недель по чашкам кофе (2 места)
rep("const weeks = Object.keys(byWeek).sort();", "const weeks = Object.keys(byWeek).sort(wkCmp);", 2)

# ---------- 6. режим БРК ----------
rep(
    "function wkNumSort(a,b){var na=Number(a),nb=Number(b);if(!isNaN(na)&&!isNaN(nb))return na-nb;return String(a).localeCompare(String(b),'ru');}",
    "function wkNumSort(a,b){return wkCmp(a,b);}"
)
rep(
    "weeks:weeksArr.slice().sort(),totalCluster:",
    "weeks:weeksArr.slice().sort(wkCmp),totalCluster:"
)
NORM_BRK = r"""  /* v3.24.46: единый формат ключей недель W49-26 во всех недельных файлах (строки sales, weeks[], stats, diag) */
  (function(){
    var wd={},wm={};
    lib.sales.forEach(function(r){if(r&&r.Week!=null&&r.Week!==''){var k=String(r.Week);if(wd[k]===undefined&&r.Date)wd[k]=r.Date;}});
    var fixKey=function(k){if(!(k in wm)){var d=wd[k];if(d&&!(d instanceof Date))d=new Date(d);if(d&&isNaN(d))d=null;wm[k]=weekCanon(k,d||null)||k;}return wm[k];};
    lib.sales.forEach(function(r){if(r&&r.Week!=null&&r.Week!==''){var k=String(r.Week);r.Week=(k in wm)?wm[k]:fixKey(k);}});
    if(lib.weeks&&lib.weeks.length)lib.weeks=wkSort([...new Set(lib.weeks.map(function(w){return fixKey(String(w));}))]);
    if(lib.stats&&Array.isArray(lib.stats.weeks))lib.stats.weeks=wkSort([...new Set(lib.stats.weeks.map(function(w){return fixKey(String(w));}))]);
    if(lib.diag&&Array.isArray(lib.diag.weeks))lib.diag.weeks=wkSort([...new Set(lib.diag.weeks.map(function(w){return fixKey(String(w));}))]);
  })();
"""
rep(
    "  if(!lib||!lib.sales||!lib.tu){alert('«'+file.name+'»: неверная структура библиотеки.');return;}\n  var weeks=wkWeeksOf(lib);",
    "  if(!lib||!lib.sales||!lib.tu){alert('«'+file.name+'»: неверная структура библиотеки.');return;}\n" + NORM_BRK + "  var weeks=wkWeeksOf(lib);"
)

# ---------- 7. пресеты/фильтры: старые ключи недель ----------
rep(
    "setSelectValue('f-week',st.week,'all');if(typeof weekMSRefresh==='function')weekMSRefresh();",
    "setSelectValue('f-week',typeof wkNormTokens==='function'?wkNormTokens(st.week):st.week,'all');if(typeof weekMSRefresh==='function')weekMSRefresh();"
)
rep("setSelectValue('c-w1',st.w1,'');", "setSelectValue('c-w1',typeof wkNormTokens==='function'?wkNormTokens(st.w1):st.w1,'');")
rep("setSelectValue('c-w2',st.w2,'');", "setSelectValue('c-w2',typeof wkNormTokens==='function'?wkNormTokens(st.w2):st.w2,'');")
rep(
    "SEL.weekSel=new Set(hid.value&&hid.value!=='all'?String(hid.value).split(','):[]);",
    "var _wt=hid.value&&hid.value!=='all'?String(hid.value).split(',').map(wkResolve).filter(function(x){return S.weeks&&S.weeks.has?S.weeks.has(x):true}):[];SEL.weekSel=new Set(_wt);if(hid.value&&hid.value!=='all'){var _nv=SEL.weekSel.size?[...SEL.weekSel].join(','):'all';if(_nv!==hid.value)hid.value=_nv;}"
)
rep(
    "SEL.clWeeks=new Set((st.clWeeks||[]).filter(x=>S.weeks.has(x)));",
    "SEL.clWeeks=new Set((st.clWeeks||[]).map(function(x){return typeof wkResolve==='function'?wkResolve(x):x;}).filter(x=>S.weeks.has(x)));"
)

# ---------- 8. встроенный конвертер v1.6 -> v1.7 ----------
CONV = r"""function wkPad2(n){n=+n;return (n<10?'0':'')+n;}
function isoWeekYearOf(d){const t=new Date(Date.UTC(d.getFullYear(),d.getMonth(),d.getDate()));const day=(t.getUTCDay()+6)%7;t.setUTCDate(t.getUTCDate()-day+3);return t.getUTCFullYear();}
function wkKeyFromDate(d){if(!d||isNaN(d))return null;return 'W'+wkPad2(isoWeek(d))+'-'+wkPad2(isoWeekYearOf(d)%100);}
function weekCanon(raw,date){
  let r=(raw===null||raw===undefined)?'':String(raw).replace(/\u00A0/g,' ').trim();
  let d=null;if(date){d=(date instanceof Date)?date:new Date(date);if(isNaN(d))d=null;}
  if(!r)return d?wkKeyFromDate(d):null;
  let wk=null,yy=null,m;
  if((m=/^W\s*(\d{1,2})(?:\s*[-\u2013\u2014]\s*(\d{2,4}))?$/i.exec(r))){wk=+m[1];if(m[2])yy=(+m[2])%100;}
  else if((m=/^(\d{1,2})\s*[-\u2013\u2014]\s*(\d{2,4})$/.exec(r))){wk=+m[1];yy=(+m[2])%100;}
  else if(/^\d{1,2}(?:\.0+)?$/.test(r)){wk=Math.round(+r);}
  if(wk===null||!(wk>=1&&wk<=53))return r;
  if(yy===null){if(!d)return r;yy=isoWeekYearOf(d)%100;}
  return 'W'+wkPad2(wk)+'-'+wkPad2(yy);
}
function wkOrder(w){const m=/^W(\d{1,2})-(\d{2})$/i.exec(String(w));if(m)return (+m[2])*100+(+m[1]);const s=String(w).trim(),n=Number(s);return (s!==''&&isFinite(n))?n:null;}
function wkCmp(a,b){const na=wkOrder(a),nb=wkOrder(b);if(na!==null&&nb!==null)return na-nb;if(na!==null)return -1;if(nb!==null)return 1;return String(a).localeCompare(String(b),'ru');}
function wkSort(arr){return (arr||[]).slice().sort(wkCmp);}
"""

rep(
    "return 1+Math.round((t-first)/604800000);}\nfunction $(id){return document.getElementById(id)}",
    "return 1+Math.round((t-first)/604800000);}\n" + CONV + "function $(id){return document.getElementById(id)}"
)
rep(
    "let week=weekRaw!==undefined&&weekRaw!==null&&weekRaw!==''?normKey(weekRaw):null;if(!week&&date)week=String(isoWeek(date));",
    "let week=weekCanon(weekRaw!==undefined&&weekRaw!==null&&weekRaw!==''?normKey(weekRaw):null,date);"
)
rep(
    "const weeks=[...S.weeks].sort((a,b)=>Number(a)-Number(b));",
    "const weeks=[...S.weeks].sort(wkCmp);"
)
rep(
    "weeks:[...S.weeks].sort(),totalCluster:S.cluster.length},sales:S.sales,tu:S.tu,cluster:S.cluster,weeks:[...S.weeks],diag:S.diag||null,rowLimits:{},catMap:CAT_MAP,plan:{}};",
    "weeks:[...S.weeks].sort(wkCmp),totalCluster:S.cluster.length},sales:S.sales,tu:S.tu,cluster:S.cluster,weeks:[...S.weeks].sort(wkCmp),diag:S.diag||null,rowLimits:{},catMap:CAT_MAP,plan:{}};"
)
# версия конвертера 1.6 -> 1.7 (только конвертер: заголовок, плашка, комментарий)
rep("<title>Конвертер library.json v1.6</title>", "<title>Конвертер library.json v1.7</title>")
rep('<span class="ver">v1.6</span>', '<span class="ver">v1.7</span>')
rep("/* ===== Конвертер library.json v1.6 — один смешанный Excel + маппинг ТУ + карта категорий ===== */",
    "/* ===== Конвертер library.json v1.7 — один смешанный Excel + маппинг ТУ + карта категорий ===== */")

# ---------- 9. версия 3.24.46 ----------
rep("<title>Аналитический Дашборд v3.24.45</title>", "<title>Аналитический Дашборд v3.24.46</title>")
rep('<div class="help-foot">Аналитический Дашборд v3.24.45 · Инструкция встроена в файл и работает без интернета.</div>',
    '<div class="help-foot">Аналитический Дашборд v3.24.46 · Инструкция встроена в файл и работает без интернета.</div>')
rep("<title>Инструкция пользователя — Аналитический Дашборд v3.24.45</title>",
    "<title>Инструкция пользователя — Аналитический Дашборд v3.24.46</title>")
rep('<div class="badge">Версия 3.24.45 · работает без интернета</div>',
    '<div class="badge">Версия 3.24.46 · работает без интернета</div>')
rep('<div class="version-badge" title="v3.24.45 — понедельный вертикальный вид матриц для 1 объекта (1 строка = 1 неделя)">v3.24.45</div>',
    '<div class="version-badge" title="v3.24.46 — единый формат имени недели W49-26 во всех режимах: конвертер, БРК-склейка, фильтры, план-факт">v3.24.46</div>')
rep("Аналитический Дашборд v3.24.45 · ${period}", "Аналитический Дашборд v3.24.46 · ${period}")
rep("'Сформировано '+today+' · Аналитический Дашборд v3.24.45'", "'Сформировано '+today+' · Аналитический Дашборд v3.24.46'")
rep("wb.Props={Title:'Аналитический Дашборд v3.24.45',Author:'Аналитический Дашборд'};",
    "wb.Props={Title:'Аналитический Дашборд v3.24.46',Author:'Аналитический Дашборд'};")
rep("'Проверка данных — Аналитический Дашборд v3.24.45'", "'Проверка данных — Аналитический Дашборд v3.24.46'")
rep("a.download='дашборд_3.24.45_с_планом_и_категориями.html';", "a.download='дашборд_3.24.46_с_планом_и_категориями.html';")
rep('<div class="footer">Аналитический Дашборд v3.24.45 · Инструкция пользователя</div>',
    '<div class="footer">Аналитический Дашборд v3.24.46 · Инструкция пользователя</div>')

WHATNEW = ("<p><b>Что нового в 3.24.46:</b> имена недель во всех режимах приводятся к единому виду "
           "<b>W49-26 · 30.11–06.12</b> (неделя + две цифры года). Встроенный конвертер library.json (v1.7) теперь сам пишет ключ "
           "недели <b>W52-26</b> вместо числового «52» (год берётся из даты строки), режим БРК при добавлении и склейке недельных "
           "файлов переводит старые и новые недели в один формат, а дашборд нормализует недели и в уже сохранённых library.json — "
           "в фильтре «Неделя», сравнении недель, план-факте и проверке данных больше нет разных подписей «52 · 21.12–27.12» и "
           "«W49-26 · 30.11–06.12» рядом. Списки недель везде сортируются по календарю, в том числе через границу года (W52-25 → W01-26); "
           "старые пресеты фильтров с числовыми неделями («45») подхватывают новые ключи автоматически.</p>\n")
rep("<p><b>Что нового в 3.24.45:</b>", WHATNEW + "<p><b>Что нового в 3.24.45:</b>")

open(DST, 'w', encoding='utf-8').write(h)
print('OK', DST, orig, '->', len(h))
