// Тесты 3.24.46: единый формат имени недели «W49-26 · 30.11–06.12»
// (ядро weekCanon/wkCmp, демо, library.json со смешанными ключами, БРК-склейка,
//  Excel с числовой «Неделей», встроенный конвертер v1.7, пресеты фильтров).
// Запуск из корня репозитория: node work/test_v32446.js
const fs = require('fs');
const { JSDOM, VirtualConsole } = require('jsdom');
const nodeCrypto = require('node:crypto');
const XLSX = require('./xlsx_bundle.js');

let pass = 0, fail = 0;
function ck(name, cond, extra) { if (cond) { pass++; console.log('PASS', name); } else { fail++; console.log('FAIL', name, extra === undefined ? '' : extra); } }
const sleep = ms => new Promise(r => setTimeout(r, ms));

function stubs(w) {
  const st = {};
  Object.defineProperty(w, 'localStorage', { configurable: true, value: { getItem: k => (k in st ? st[k] : null), setItem: (k, v) => { st[k] = String(v); }, removeItem: k => { delete st[k]; } } });
  w.ResizeObserver = class { observe() { } unobserve() { } disconnect() { } };
  w.Path2D = class { moveTo() { } lineTo() { } arc() { } rect() { } closePath() { } addPath() { } };
  w.HTMLCanvasElement.prototype.getContext = function () {
    const c = this;
    return new Proxy({}, { get(t, p) { if (p === 'canvas') return c; if (p === 'measureText') return () => ({ width: 10 }); if (p === 'createLinearGradient' || p === 'createRadialGradient') return () => ({ addColorStop() { } }); if (p === 'getImageData') return () => ({ data: new Uint8ClampedArray(4) }); return typeof p === 'string' ? () => { } : undefined; }, set() { return true; } });
  };
  w.HTMLCanvasElement.prototype.toDataURL = () => 'data:image/png;base64,x';
  w.HTMLElement.prototype.scrollIntoView = function () { }; w.scrollTo = function () { };
  w.__alerts = []; w.__blobs = []; w.__prompts = [];
  w.alert = m => { w.__alerts.push(String(m)); };
  w.prompt = () => (w.__prompts.length ? w.__prompts.shift() : '1234');
  w.confirm = () => true;
  w.URL.createObjectURL = b => { w.__blobs.push(b); return 'blob:' + w.__blobs.length; };
  w.URL.revokeObjectURL = () => { };
  w.HTMLAnchorElement.prototype.click = function () { };
}
function makeDom(html, label) {
  const vc = new VirtualConsole(); const errs = [];
  vc.on('jsdomError', e => errs.push(label + ' jsdomError: ' + ((e.detail && e.detail.message) || e.message)));
  const dom = new JSDOM(html, { runScripts: 'dangerously', pretendToBeVisual: true, url: 'file:///x.html', virtualConsole: vc, beforeParse(window) { stubs(window); } });
  const w = dom.window;
  Object.defineProperty(w, 'crypto', { configurable: true, value: nodeCrypto.webcrypto });
  w.TextEncoder = TextEncoder; w.TextDecoder = TextDecoder;
  return { w, errs };
}
const blobText = (w, b) => new Promise((res, rej) => { const r = new w.FileReader(); r.onload = () => res(r.result); r.onerror = rej; r.readAsText(b); });
function waitLoad(w) { return new Promise(res => { if (w.document.readyState === 'complete') res(); else w.addEventListener('load', res); }); }
function mkDiag(weeks) {
  return { files: {}, rawRows: 0, accepted: 0, emptyRows: 0, skipped: {}, skippedRevenue: {}, deniedDetail: {}, skipDetail: {}, noTU: {}, noTURevenue: {}, unrecognized: [], unrecognizedRevenue: {}, categories: {}, rawRevenue: 0, acceptedRevenue: 0, negativeRows: 0, duplicateGroups: 0, duplicateSamples: [], duplicateTU: [], storesInSales: [], storesInTU: [], weeks: weeks, dateMin: null, dateMax: null };
}
const WEEK_RE = /^W\d{2}-\d{2}$/;

(async () => {
  const html = fs.readFileSync('3.24.46.html', 'utf8');
  const { w, errs } = makeDom(html, 'dash');
  const ev = s => w.eval(s);
  await waitLoad(w); await sleep(200);
  try {
    // ================= A. Ядро: канонизация ключей недель =================
    ck('A1. weekCanon: «52» + дата 21.12.2026 → W52-26', ev("weekCanon('52', new Date(2026,11,21))") === 'W52-26', ev("weekCanon('52', new Date(2026,11,21))"));
    ck('A2. weekCanon: «W49-26» остаётся W49-26', ev("weekCanon('W49-26', null)") === 'W49-26');
    ck('A3. weekCanon: «49-26» → W49-26', ev("weekCanon('49-26', null)") === 'W49-26');
    ck('A4. weekCanon: число 45 + 03.11.2025 → W45-25', ev("weekCanon(45, new Date(2025,10,3))") === 'W45-25', ev("weekCanon(45, new Date(2025,10,3))"));
    ck('A5. weekCanon: пусто + дата → W04-25 (ISO из даты)', ev("weekCanon('', new Date(2025,0,22))") === 'W04-25', ev("weekCanon('', new Date(2025,0,22))"));
    ck('A6. weekCanon: «1» + 29.12.2025 → W01-26 (граница года)', ev("weekCanon('1', new Date(2025,11,29))") === 'W01-26', ev("weekCanon('1', new Date(2025,11,29))"));
    ck('A7. weekCanon: «52» без даты — как есть (год неизвестен)', ev("weekCanon('52', null)") === '52');
    ck('A8. weekCanon: нераспознанное «нед 5» — как есть', ev("weekCanon('нед 5', null)") === 'нед 5');
    ck('A9. wkSort: календарный порядок через границу года',
      JSON.stringify(ev("['W52-25','W01-26','W49-26','W52-26'].sort(wkCmp)")) === JSON.stringify(['W52-25', 'W01-26', 'W49-26', 'W52-26']),
      JSON.stringify(ev("['W52-25','W01-26','W49-26','W52-26'].sort(wkCmp)")));
    ck('A10. wkSort: старые числовые ключи раньше W-ключей',
      JSON.stringify(ev("['52','45','W49-26'].sort(wkCmp)")) === JSON.stringify(['45', '52', 'W49-26']));

    // ================= B. Демо-режим =================
    w.activateAnalystMode(); await sleep(100);
    ev("enterDemo()"); await sleep(150);
    ck('B1. демо: недели W45-26/W46-26/W47-26', JSON.stringify(ev("wkSort([...S.weeks])")) === JSON.stringify(['W45-26', 'W46-26', 'W47-26']), JSON.stringify(ev("[...S.weeks]")));
    ck('B2. демо: Week в строках = W-ключи', ev("S.sales.every(function(r){return /^W\\d{2}-\\d{2}$/.test(String(r.Week))})") === true);
    ck('B3. демо: diag.weeks = W45-26/W46-26/W47-26', JSON.stringify(ev("S.diag.weeks")) === JSON.stringify(['W45-26', 'W46-26', 'W47-26']));
    ck('B4. weekLabel: W45-26 · 02.11–06.11', ev("weekLabel('W45-26')") === 'W45-26 · 02.11–06.11', ev("weekLabel('W45-26')"));
    ev("document.querySelector('#ms-week .ms-btn').click()"); await sleep(60);
    const msText0 = w.document.getElementById('ms-week').querySelector('.ms-list').textContent;
    ck('B5. фильтр «Неделя» (демо): подписи W45-26 · 02.11–06.11 и т.д.', msText0.includes('W45-26 · 02.11–06.11') && msText0.includes('W47-26 · 16.11–20.11') && !/\b45 · /.test(msText0), msText0.slice(0, 160));
    ck('B6. c-w1: значения W45-26, W46-26, W47-26', JSON.stringify(ev("Array.from(document.getElementById('c-w1').options).map(function(o){return o.value}).filter(Boolean)")) === JSON.stringify(['W45-26', 'W46-26', 'W47-26']));
    ck('B7. c-w1: подпись опции = weekLabel', ev("document.getElementById('c-w1').options[1].textContent") === 'W45-26 · 02.11–06.11', ev("document.getElementById('c-w1').options[1].textContent"));

    // ================= C. library.json со смешанными ключами недель =================
    const day = (iso) => iso + 'T12:00:00';
    const mkRows = (weekRaw, dates) => dates.map((d, i) => ({ Category: 'ГЕ', Store: 'Магазин №5', City: 'г. Волгоград', TU: 'ТУ-1', Date: day(d), Week: weekRaw, PLU_ID: '101', PLU_Name: 'ГЕ блюдо 101', UI3: '', UI4: '', UI3ID: '', UI4ID: '', Revenue: 1000 + i, LossRub: 50, SoldKg: 10, LossKg: 0.5 }));
    const tuObj = { 'Магазин №5': { 'ТУ': 'ТУ-1', 'Город': 'г. Волгоград', 'ГЕ': 'да', 'КОК': 'да', 'кафе': 'да', 'Пекарня': 'да', 'Уровень кластеризации': 'базовый' } };
    const W49 = ['2026-11-30', '2026-12-01', '2026-12-02', '2026-12-03', '2026-12-04', '2026-12-05', '2026-12-06'];
    const W52 = ['2026-12-21', '2026-12-22', '2026-12-23', '2026-12-24', '2026-12-25', '2026-12-26', '2026-12-27'];
    const libMIX = {
      version: '1.0', createdAt: new Date().toISOString(),
      stats: { totalSales: 14, totalObjects: 1, totalCities: 1, totalTUs: 1, weeks: ['W49-26', '52'], totalCluster: 0 },
      sales: [...mkRows('W49-26', W49), ...mkRows('52', W52)],
      tu: tuObj, cluster: [], weeks: ['W49-26', '52'],
      diag: mkDiag(['W49-26', '52']), rowLimits: {}, catMap: null, plan: {}
    };
    ev("window.__libMIX=" + JSON.stringify(libMIX));
    ev("applyLibraryData(window.__libMIX)"); await sleep(200);
    ck('C1. applyLibraryData: S.weeks = W49-26, W52-26', JSON.stringify(ev("wkSort([...S.weeks])")) === JSON.stringify(['W49-26', 'W52-26']), JSON.stringify(ev("[...S.weeks]")));
    ck('C2. applyLibraryData: все строки sales.Week = W-ключи', ev("S.sales.every(function(r){return /^W\\d{2}-\\d{2}$/.test(String(r.Week))})") === true);
    ck('C3. applyLibraryData: 7 строк недели 52 → W52-26', ev("S.sales.filter(function(r){return r.Week==='W52-26'}).length") === 7 && ev("S.sales.filter(function(r){return r.Week==='W52-26'}).every(function(r){return String(r.Date).indexOf('Dec 2') >= 0 || new Date(r.Date).getMonth() === 11})") === true);
    ck('C4. applyLibraryData: diag.weeks = W49-26, W52-26', JSON.stringify(ev("S.diag.weeks")) === JSON.stringify(['W49-26', 'W52-26']), JSON.stringify(ev("S.diag.weeks")));
    ck('C5. weekLabel: W49-26 · 30.11–06.12', ev("weekLabel('W49-26')") === 'W49-26 · 30.11–06.12', ev("weekLabel('W49-26')"));
    ck('C6. weekLabel: W52-26 · 21.12–27.12', ev("weekLabel('W52-26')") === 'W52-26 · 21.12–27.12', ev("weekLabel('W52-26')"));
    ev("document.querySelector('#ms-week .ms-btn').click()"); await sleep(60);
    const msText = w.document.getElementById('ms-week').querySelector('.ms-list').textContent;
    ck('C7. фильтр «Неделя»: W49-26 и W52-26 рядом, без «52 · 21.12»', msText.includes('W49-26 · 30.11–06.12') && msText.includes('W52-26 · 21.12–27.12') && msText.indexOf('52 · 21.12') < 0, msText.slice(0, 200));
    ck('C8. c-w1: порядок W49-26 → W52-26', JSON.stringify(ev("Array.from(document.getElementById('c-w1').options).map(function(o){return o.value}).filter(Boolean)")) === JSON.stringify(['W49-26', 'W52-26']));
    ev("(function(){var h=document.getElementById('f-week');h.value='W52-26';weekMSRefresh();upd();})()"); await sleep(100);
    ck('C9. фильтр по неделе W52-26 отбирает 7 строк', ev("getFiltered().length") === 7 && ev("SEL.weekSel.has('W52-26')") === true, ev("getFiltered().length"));
    ev("(function(){var h=document.getElementById('f-week');h.value='all';weekMSRefresh();upd();})()"); await sleep(80);
    ck('C10. сброс фильтра недели: все 14 строк', ev("getFiltered().length") === 14, ev("getFiltered().length"));

    // ================= D. Пресеты фильтров со старыми ключами =================
    ev("applyFilterState({cats:Object.keys(CAT_MAP),week:'52',from:'',to:'',w1:'',w2:'',tu:[],city:[],store:[],clStore:[],clWeeks:[]})"); await sleep(120);
    ck('D1. пресет с «52» подхватывает W52-26', ev("SEL.weekSel.has('W52-26')") === true && ev("getFiltered().length") === 7, JSON.stringify(ev("[...SEL.weekSel]")));
    ev("applyFilterState({cats:Object.keys(CAT_MAP),week:'45',from:'',to:'',w1:'',w2:'',tu:[],city:[],store:[],clStore:[],clWeeks:[]})"); await sleep(120);
    ck('D2. пресет с несуществующей «45» не ломает фильтр (показывает всё)', ev("SEL.weekSel.size") === 0 && ev("getFiltered().length") === 14, ev("getFiltered().length"));

    // ================= E. БРК: сшивка старых и новых недель =================
    const wkSales = (weekRaw, dates) => dates.slice(0, 3).map((d, i) => ({ Category: 'ГЕ', Store: 'Магазин №5', City: 'г. Волгоград', TU: 'ТУ-1', Date: day(d), Week: weekRaw, PLU_ID: '101', PLU_Name: 'ГЕ блюдо 101', Revenue: 100 + i, LossRub: 5, SoldKg: 1, LossKg: 0 }));
    const libA = { version: '1.0', createdAt: '2026-12-07T00:00:00.000Z', sales: wkSales('W49-26', W49), tu: tuObj, cluster: [], weeks: ['W49-26'], diag: mkDiag(['W49-26']), rowLimits: {}, catMap: null };
    const libB = { version: '1.0', createdAt: '2026-12-28T00:00:00.000Z', sales: wkSales('52', W52), tu: tuObj, cluster: [], weeks: ['52'], diag: mkDiag(['52']), rowLimits: {}, catMap: null };
    ev("wkReset()");
    w.__fA = new w.File([JSON.stringify(libA)], 'week49.json');
    w.__fB = new w.File([JSON.stringify(libB)], 'week52.json');
    await ev("ingestWeek(window.__fA)");
    await ev("ingestWeek(window.__fB)");
    ck('E1. БРК: недели файлов W49-26 и W52-26', JSON.stringify(ev("WK.files.map(function(f){return f.weeks})")) === JSON.stringify([['W49-26'], ['W52-26']]), JSON.stringify(ev("WK.files.map(function(f){return f.weeks})")));
    ck('E2. БРК: WK.seen по каноническим ключам', JSON.stringify(ev("Object.keys(WK.seen).sort()")) === JSON.stringify(['W49-26', 'W52-26']));
    const pieceB = await ev("fileText(WK.files[1].piece)");
    ck('E3. БРК: кусок файла переписан на "Week":"W52-26"', pieceB.includes('"Week":"W52-26"') && !pieceB.includes('"Week":"52"'), pieceB.slice(0, 120));
    ck('E4. БРК: diag в файле нормализован (W52-26)', JSON.stringify(ev("WK.files[1].diag && WK.files[1].diag.weeks")) === JSON.stringify(['W52-26']), JSON.stringify(ev("WK.files[1].diag && WK.files[1].diag.weeks")));
    // дубль той же недели в другом формате — должен распознаваться как дубликат и заменять файл
    const libB2 = { version: '1.0', createdAt: '2026-12-29T00:00:00.000Z', sales: wkSales('W52-26', W52), tu: tuObj, cluster: [], weeks: ['W52-26'], diag: mkDiag(['W52-26']), rowLimits: {}, catMap: null };
    w.__fB2 = new w.File([JSON.stringify(libB2)], 'week52-new.json');
    await ev("ingestWeek(window.__fB2)");
    ck('E5. БРК: дубль недели в другом формате распознан (замена файла)', JSON.stringify(ev("WK.files.map(function(f){return f.name})")) === JSON.stringify(['week49.json', 'week52-new.json']), JSON.stringify(ev("WK.files.map(function(f){return f.name})")));
    // склейка
    w.__prompts = ['glue.json', '1234']; w.__alerts = []; w.__blobs = [];
    await ev("glueWeeks()");
    await sleep(100);
    const glueBlob = w.__blobs[w.__blobs.length - 1];
    const glueText = await blobText(w, glueBlob);
    const wrap = JSON.parse(glueText);
    ck('E6. склейка: файл зашифрован (wrapper)', wrap.encrypted === true && !!wrap.data);
    const plain = await ev("decryptData(" + JSON.stringify(wrap.data) + ", '1234')");
    const gl = JSON.parse(plain);
    ck('E7. склейка: weeks = [W49-26, W52-26]', JSON.stringify(gl.weeks) === JSON.stringify(['W49-26', 'W52-26']), JSON.stringify(gl.weeks));
    ck('E8. склейка: stats.weeks = [W49-26, W52-26]', JSON.stringify(gl.stats.weeks) === JSON.stringify(['W49-26', 'W52-26']), JSON.stringify(gl.stats.weeks));
    ck('E9. склейка: все строки sales.Week = W-ключи (6 строк)', gl.sales.length === 6 && gl.sales.every(r => WEEK_RE.test(String(r.Week))), JSON.stringify(gl.sales.map(r => r.Week)));
    ck('E10. склейка: diag.weeks = [W49-26, W52-26]', JSON.stringify(gl.diag.weeks) === JSON.stringify(['W49-26', 'W52-26']), JSON.stringify(gl.diag && gl.diag.weeks));
    ck('E11. склейка: в сообщении «Недель: 2»', w.__alerts.some(a => a.indexOf('Недель: 2') >= 0), JSON.stringify(w.__alerts).slice(0, 160));

    // ================= F. Excel с числовой колонкой «Неделя» (дашборд) =================
    const d2 = makeDom(html, 'xlsx'); const w2 = d2.w; const ev2 = s => w2.eval(s);
    await waitLoad(w2); await sleep(150);
    w2.activateAnalystMode(); await sleep(80);
    w2.handleFile({ files: [new w2.File([fs.readFileSync('test/ge.xlsx')], 'ge.xlsx')] }, 'ge');
    w2.handleFile({ files: [new w2.File([fs.readFileSync('test/tu.xlsx')], 'tu.xlsx')] }, 'tu');
    await sleep(2000);
    ck('F1. xlsx (неделя 45/46 числом) → W45-25, W46-25', JSON.stringify(ev2("wkSort([...S.weeks])")) === JSON.stringify(['W45-25', 'W46-25']), JSON.stringify(ev2("[...S.weeks]")));
    ck('F2. xlsx: подпись W45-25 · 03.11–12.11 (диапазон дат из данных)', ev2("weekLabel('W45-25')") === 'W45-25 · 03.11–12.11', ev2("weekLabel('W45-25')"));
    ck('F3. xlsx: diag.weeks = W45-25, W46-25', JSON.stringify(ev2("S.diag && S.diag.weeks")) === JSON.stringify(['W45-25', 'W46-25']), JSON.stringify(ev2("S.diag && S.diag.weeks")));

    // ================= G. Встроенный конвертер v1.7 =================
    const ci = html.indexOf('id="converter-src"'); const cs = html.indexOf('>', ci) + 1; const ce = html.lastIndexOf('</script>');
    let conv = html.slice(cs, ce).replace(/<\\\/script>/g, '</' + 'script>').replace(/<script >/g, '<' + 'script>');
    ck('G0. converter-src: версия v1.7', conv.includes('Конвертер library.json v1.7') && conv.includes('<span class="ver">v1.7</span>'));
    const cdom = makeDom(conv, 'conv'); const cw = cdom.w; const cev = s => cw.eval(s);
    await waitLoad(cw); await sleep(400);
    cw.onTU({ files: [new cw.File([fs.readFileSync('test/tu.xlsx')], 'tu.xlsx')], value: '' });
    await sleep(900);
    cw.onData({ files: [new cw.File([fs.readFileSync('test/ge.xlsx')], 'ge.xlsx')], value: '' });
    await sleep(1600);
    ck('G1. конвертер: колонка «Неделя» 45/46 → W45-25, W46-25', JSON.stringify(cev("wkSort([...S.weeks])")) === JSON.stringify(['W45-25', 'W46-25']), JSON.stringify(cev("[...S.weeks]")));
    ck('G2. конвертер: подпись в отчёте W45-25 · 03.11–12.11', cw.document.body.textContent.includes('W45-25 · 03.11–12.11'));
    cw.onData({ files: [new cw.File([fs.readFileSync('test/weeks52.xlsx')], 'weeks52.xlsx')], value: '' });
    await sleep(1600);
    ck('G3. конвертер: без колонки «Неделя» → ISO-неделя W52-26', JSON.stringify(cev("wkSort([...S.weeks])")) === JSON.stringify(['W52-26']), JSON.stringify(cev("[...S.weeks]")));
    ck('G4. конвертер: подпись W52-26 · 21.12–27.12', cw.document.body.textContent.includes('W52-26 · 21.12–27.12'));
    ck('G5. конвертер: строки sales.Week = W52-26', cev("S.sales.length") > 0 && cev("S.sales.every(function(r){return r.Week==='W52-26'})") === true);
    ck('G6. конвертер: diag.weeks = [W52-26]', JSON.stringify(cev("S.diag && S.diag.weeks")) === JSON.stringify(['W52-26']), JSON.stringify(cev("S.diag && S.diag.weeks")));
    // экспорт library.json из конвертера
    cw.document.getElementById('pw').value = 'test1234';
    cw.document.getElementById('fname').value = 'conv46.json';
    cw.__blobs = [];
    await cw.doExport(); await sleep(100);
    const cb = cw.__blobs[cw.__blobs.length - 1];
    const ctext = await blobText(cw, cb);
    const cwrap = JSON.parse(ctext);
    const cplain = await cev("decryptData(" + JSON.stringify(cwrap.data) + ", 'test1234')");
    const clib = JSON.parse(cplain);
    ck('G7. конвертер: library.weeks = [W52-26]', JSON.stringify(clib.weeks) === JSON.stringify(['W52-26']), JSON.stringify(clib.weeks));
    ck('G8. конвертер: library.sales.Week = W52-26', clib.sales.length > 0 && clib.sales.every(r => r.Week === 'W52-26'));
    ck('G9. конвертер: library.stats.weeks = [W52-26]', JSON.stringify(clib.stats.weeks) === JSON.stringify(['W52-26']), JSON.stringify(clib.stats.weeks));

    console.log('ERRS:', [].concat(errs, d2.errs, cdom.errs).slice(0, 8).join(' | ') || 'none');
    console.log('RESULT pass=' + pass + ' fail=' + fail);
  } catch (e) {
    console.log('ERR', e.stack || e);
    console.log('ERRS:', [].concat(errs).slice(0, 8).join(' | ') || 'none');
    console.log('RESULT pass=' + pass + ' fail=' + fail);
  }
  process.exit(0);
})();
