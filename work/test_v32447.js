// Тесты 3.24.47:
// 1) Слайд «План-факт» в презентации за выбранный на вкладке «План-факт» месяц (и неделю);
// 2) Выгрузка презентации PowerPoint при выборе нескольких ТУ (и «Все ТУ»):
//    - активация кнопки и подтверждение;
//    - раздел «Сеть (УСК)» со сводкой по ТУ, рейтингом ТУ и лучшими/проблемными объектами;
//    - адаптация под большое число объектов (топ-12 выручка + топ-12 % потерь, нативные матрицы и сравнения недель по ТУ,
//      сводка План-факт по ТУ + полная пагинация всех объектов без обрезки, сводка Кластеризации по ТУ + нарушения);
//    - стресс-тест на 12 ТУ × 12 объектов = 144 магазина;
//    - реальная сборка .pptx и проверка OOXML (границы всех фигур/таблиц в пределах 13.333×7.5 in, отсутствие NaN/undefined/[object Object]);
//    - регресс 1 ТУ (УСК не включается, стандартные слайды сохранены).
// Запуск из корня репозитория: node work/test_v32447.js
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const { JSDOM, VirtualConsole } = require('jsdom');
const nodeCrypto = require('node:crypto');

let pass = 0, fail = 0;
const T0=Date.now(); function ck(name, cond, extra) { 
  if (cond) { pass++; console.log('PASS', name); }
  else { fail++; console.log('FAIL', name, extra === undefined ? '' : extra); }
}
const sleep = ms => new Promise(r => setTimeout(r, ms));

function stubs(w) {
  const st = {};
  Object.defineProperty(w, 'localStorage', {
    configurable: true,
    value: { getItem: k => (k in st ? st[k] : null), setItem: (k, v) => { st[k] = String(v); }, removeItem: k => { delete st[k]; } }
  });
  w.ResizeObserver = class { observe() { } unobserve() { } disconnect() { } };
  w.requestAnimationFrame = () => 1;
  w.cancelAnimationFrame = () => { };
  w.Path2D = class { moveTo() { } lineTo() { } arc() { } rect() { } closePath() { } addPath() { } };
  w.HTMLCanvasElement.prototype.getContext = function () {
    const c = this;
    return new Proxy({}, {
      get(t, p) {
        if (p === 'canvas') return c;
        if (p === 'measureText') return () => ({ width: 10 });
        if (p === 'createLinearGradient' || p === 'createRadialGradient') return () => ({ addColorStop() { } });
        if (p === 'getImageData') return (x, y, gw, gh) => ({ data: new Uint8ClampedArray(Math.max(4, (gw || 1) * (gh || 1) * 4)).fill(255) });
        return typeof p === 'string' ? () => { } : undefined;
      },
      set() { return true; }
    });
  };
  w.HTMLCanvasElement.prototype.toDataURL = () => 'oss://agent-platform-artifact-cn-shanghai-prod-1-1/runtime-assets/trace-media/v1/vl-media/group-a1c27121dd51468995530d298f323864-p4/ap-harbor-18068b76d9ea4516-p4/693e9af84d3d_06294656.png';
  w.HTMLElement.prototype.scrollIntoView = function () { };
  w.scrollTo = function () { };
  w.__alerts = [];
  w.__blobs = [];
  w.alert = m => { w.__alerts.push(String(m)); };
  w.prompt = () => '1234';
  w.confirm = () => true;
  w.URL.createObjectURL = b => { w.__blobs.push(b); return 'blob:' + w.__blobs.length; };
  w.URL.revokeObjectURL = () => { };
  w.HTMLAnchorElement.prototype.click = function () { };
}

function makeDom(html, label) {
  const vc = new VirtualConsole();
  const errs = [];
  vc.on('jsdomError', e => errs.push(label + ' jsdomError: ' + ((e.detail && e.detail.message) || e.message)));
  const dom = new JSDOM(html, {
    runScripts: 'dangerously',
    pretendToBeVisual: true,
    url: 'file:///x.html',
    virtualConsole: vc,
    beforeParse(window) {
      stubs(window);
    }
  });
  const w = dom.window;
  Object.defineProperty(w, 'crypto', { configurable: true, value: nodeCrypto.webcrypto });
  w.TextEncoder = TextEncoder;
  w.TextDecoder = TextDecoder;
  return { w, errs };
}

function waitLoad(w) {
  return new Promise(res => {
    if (w.document.readyState === 'complete') res();
    else w.addEventListener('load', res);
  });
}

function buildSyntheticLibrary(numTUs, storesPerTU, includeClusters) {
  const sales = [];
  const tu = {};
  const cluster = [];
  const weeks = ['W44-26', 'W45-26', 'W46-26'];
  const weekDates = {
    'W44-26': ['2026-10-26', '2026-10-27', '2026-10-28', '2026-10-29', '2026-10-30'],
    'W45-26': ['2026-11-02', '2026-11-03', '2026-11-04', '2026-11-05', '2026-11-06'],
    'W46-26': ['2026-11-09', '2026-11-10', '2026-11-11', '2026-11-12', '2026-11-13']
  };
  const cats = ['ГЕ', 'КОК', 'Кофе', 'Пекарня'];
  for (let t = 1; t <= numTUs; t++) {
    const tuName = 'ТУ-' + t;
    for (let s = 1; s <= storesPerTU; s++) {
      const storeName = `Магазин Т${t}-№${s}`;
      const city = `Город-${t}-${(s % 3) + 1}`;
      tu[storeName] = {
        'ТУ': tuName,
        'Город': city,
        'ФИО ТУ': `Менеджер ТУ-${t}`,
        'ГЕ': 'да',
        'КОК': 'да',
        'кафе': 'да',
        'Пекарня': 'да',
        'Уровень кластеризации': s % 2 === 0 ? 'базовый' : 'расширенный'
      };
      for (const wk of weeks) {
        for (const iso of weekDates[wk]) {
          for (let ci = 0; ci < cats.length; ci++) {
            const cat = cats[ci];
            const baseRev = (ci === 0 ? 12000 : ci === 1 ? 9000 : ci === 2 ? 5000 : 4000) * (1 + (t * 7 + s * 3) % 11 / 10);
            const lossRate = 0.015 + ((t * 5 + s * 2 + ci) % 9) * 0.008;
            sales.push({
              Category: cat,
              Store: storeName,
              City: city,
              TU: tuName,
              Date: iso + 'T12:00:00',
              Week: wk,
              PLU_ID: `${ci + 1}0${(s % 4) + 1}`,
              PLU_Name: `${cat} позиция ${(s % 4) + 1}`,
              UI3: '', UI4: '', UI3ID: '', UI4ID: '',
              Revenue: Math.round(baseRev),
              LossRub: Math.round(baseRev * lossRate),
              SoldKg: Math.round((ci === 2 ? 45 : 60) * (1 + (s % 5) * 0.1)),
              LossKg: 3
            });
          }
        }
      }
    }
  }
  if (includeClusters) {
    cluster.push(
      { 'PLU ИД': '201', 'PLU': 'КОК блюдо 1', 'Тип': 'Пицца', 'Ассортиментный кластер': 'базовый' },
      { 'PLU ИД': '202', 'PLU': 'КОК блюдо 2', 'Тип': 'Пицца', 'Ассортиментный кластер': 'базовый' },
      { 'PLU ИД': '209', 'PLU': 'КОК редкое 9', 'Тип': 'Гриль', 'Ассортиментный кластер': 'расширенный' }
    );
  }
  const planOct = {};
  const planNov = {};
  Object.keys(tu).forEach((st, idx) => {
    const revOct = 5000000 + idx * 100000;
    const revNov = 9000000 + idx * 150000;
    planOct[st] = {
      'КОК': { rev: Math.round(revOct * 0.35), pct: 3.5 },
      'Пекарня': { rev: Math.round(revOct * 0.20), pct: 4.0 },
      'Итого': { rev: revOct, pct: 3.2 }
    };
    planNov[st] = {
      'КОК': { rev: Math.round(revNov * 0.35), pct: 3.0 },
      'Пекарня': { rev: Math.round(revNov * 0.20), pct: 3.5 },
      'Итого': { rev: revNov, pct: 2.8 }
    };
  });
  return {
    version: '1.0',
    createdAt: new Date().toISOString(),
    stats: { totalSales: sales.length, totalObjects: Object.keys(tu).length, totalCities: numTUs * 3, totalTUs: numTUs, weeks, totalCluster: cluster.length },
    sales, tu, cluster, weeks,
    diag: { files: {}, rawRows: sales.length, accepted: sales.length, emptyRows: 0, skipped: {}, skippedRevenue: {}, deniedDetail: {}, skipDetail: {}, noTU: {}, noTURevenue: {}, unrecognized: [], unrecognizedRevenue: {}, categories: {}, rawRevenue: 0, acceptedRevenue: 0, negativeRows: 0, duplicateGroups: 0, duplicateSamples: [], duplicateTU: [], storesInSales: Object.keys(tu), storesInTU: Object.keys(tu), weeks, dateMin: '2026-10-26', dateMax: '2026-11-13' },
    rowLimits: {},
    catMap: null,
    plan: { '2026-10': planOct, '2026-11': planNov }
  };
}

function extractSlidesSummary(slides) {
  return slides.map((s, idx) => {
    const objs = s._slideObjects || [];
    const texts = [];
    let tableCount = 0;
    let tableRows = 0;
    objs.forEach(o => {
      if (o.text) {
        if (Array.isArray(o.text)) o.text.forEach(p => { if (p && p.text != null) texts.push(String(p.text)); });
        else texts.push(String(o.text));
      }
      const tblRows = Array.isArray(o.arrTabRows) ? o.arrTabRows
        : (Array.isArray(o.rows) ? o.rows : (o.options && Array.isArray(o.options.rows) ? o.options.rows : null));
      if (tblRows) {
        tableCount++;
        tableRows += tblRows.length;
        tblRows.forEach(r => {
          if (Array.isArray(r)) r.forEach(c => {
            if (c && c.text != null) {
              if (Array.isArray(c.text)) c.text.forEach(p => { if (p && p.text != null) texts.push(String(p.text)); });
              else texts.push(String(c.text));
            }
          });
        });
      }
    });
    return { idx: idx + 1, text: texts.join(' | '), tableCount, tableRows, rawJson: JSON.stringify(objs) };
  });
}

function validatePptxZip(pptxBuf, label) {
  const tmpPptx = path.join('/tmp', `test_${label}_${Date.now()}.pptx`);
  fs.writeFileSync(tmpPptx, pptxBuf);
  const pyScript = `
import sys, zipfile, xml.etree.ElementTree as ET, json
EMU_PER_IN = 914400.0
MAX_W, MAX_H = 13.35, 7.55
path = sys.argv[1]
res = {'slides': 0, 'bad_tokens': [], 'oob': [], 'table_over_footer': []}
with zipfile.ZipFile(path, 'r') as z:
    slides = sorted([n for n in z.namelist() if n.startswith('ppt/slides/slide') and n.endswith('.xml')],
                    key=lambda n: int(n.split('slide')[-1].split('.')[0]))
    res['slides'] = len(slides)
    for sn in slides:
        raw = z.read(sn).decode('utf-8')
        for tok in ['[object Object]', 'NaN', 'undefined']:
            if tok in raw:
                res['bad_tokens'].append((sn, tok))
        root = ET.fromstring(raw)
        # check bounding boxes of all sp/pic/graphicFrame xfrm
        for elem in root.iter():
            tag = elem.tag.split('}')[-1]
            if tag in ('sp', 'pic', 'graphicFrame'):
                off = None; ext = None; tr_sum = 0
                for ch in elem.iter():
                    ctag = ch.tag.split('}')[-1]
                    if ctag == 'off' and off is None:
                        off = (int(ch.attrib.get('x', 0)), int(ch.attrib.get('y', 0)))
                    elif ctag == 'ext' and ext is None:
                        ext = (int(ch.attrib.get('cx', 0)), int(ch.attrib.get('cy', 0)))
                    elif ctag == 'tr' and 'h' in ch.attrib:
                        tr_sum += int(ch.attrib['h'])
                if off and ext:
                    x = off[0] / EMU_PER_IN; y = off[1] / EMU_PER_IN
                    w = ext[0] / EMU_PER_IN; h = ext[1] / EMU_PER_IN
                    if x < -0.02 or y < -0.02 or (x + w) > MAX_W or (y + h) > MAX_H:
                        res['oob'].append((sn, tag, round(x, 2), round(y, 2), round(x+w, 2), round(y+h, 2)))
                    if tag == 'graphicFrame' and tr_sum > 0:
                        tb = (off[1] + tr_sum) / EMU_PER_IN
                        if tb > 7.15:
                            res['table_over_footer'].append((sn, round(y, 2), round(tb, 2)))
print(json.dumps(res, ensure_ascii=False))
`;
  try {
    const out = execFileSync('python3', ['-c', pyScript, tmpPptx], { encoding: 'utf8' });
    return JSON.parse(out);
  } finally {
    try { fs.unlinkSync(tmpPptx); } catch (e) { }
  }
}

(async () => {
  const html = fs.readFileSync('3.24.47.html', 'utf8');
  const { w, errs } = makeDom(html, 'dash32447');
  const ev = s => w.eval(s);
  await waitLoad(w);
  await sleep(200);

  // Fast deterministic html2canvas stub returning properly sized canvas
  ev(`window.html2canvas = function(el){
    var w = Math.min(2400, Math.max(400, (el && el.scrollWidth) || 1000));
    var h = Math.min(4000, Math.max(300, (el && el.scrollHeight) || 600));
    return Promise.resolve({
      width: w, height: h,
      toDataURL: function(){ return 'oss://agent-platform-artifact-cn-shanghai-prod-1-1/runtime-assets/trace-media/v1/vl-media/group-a1c27121dd51468995530d298f323864-p4/ap-harbor-18068b76d9ea4516-p4/693e9af84d3d_06294656.png'; },
      getContext: function(){ return { drawImage: function(){} }; }
    });
  };`);

  try {
    // ================= A. Кнопка презентации до и после загрузки данных =================
    const btnPptx = w.document.getElementById('btn-pptx');
    ck('A1. до загрузки данных кнопка Презентация неактивна', btnPptx.disabled === true);

    w.activateAnalystMode();
    await sleep(150);

    // Проверяем, что настоящий Chart.js корректно создаёт график в 3.24.47.html
    const realChartOk = ev(`(function(){
      var cv = document.createElement('canvas');
      var ch = new Chart(cv, { type: 'bar', data: { labels: ['A'], datasets: [{ label: 'X', data: [1] }] }, options: { responsive: false, animation: false } });
      var ok = !!(ch && ch.canvas === cv);
      ch.destroy();
      return ok;
    })()`);
    ck('A1b. встроенный Chart.js создаёт и уничтожает график без ошибок', realChartOk === true);

    // Для массовых тестов презентации (60–144 магазина) подменяем Chart на лёгкий совместимый стенд,
    // т.к. настоящий Chart.js в jsdom тратит ~1.8 с на каждый canvas (6 графиков × N вкладок > 30 с)
    ev(`window.Chart = function(ctx, cfg){
      this.canvas = (ctx && ctx.canvas) ? ctx.canvas : ctx;
      this.ctx = ctx;
      this.config = cfg || {};
      this.data = (cfg && cfg.data) || { labels: [], datasets: [] };
      this.options = (cfg && cfg.options) || {};
      this.destroy = function(){};
      this.stop = function(){};
      this.update = function(){};
      this.resize = function(){};
      this.draw = function(){};
    };`);

    const lib5 = buildSyntheticLibrary(5, 12, true); // 5 ТУ × 12 объектов = 60 магазинов
    ev('window.__lib5 = ' + JSON.stringify(lib5));
    ev('applyLibraryData(window.__lib5)');
    await sleep(150);

    ck('A2. после загрузки данных кнопка Презентация активна (Все ТУ)', btnPptx.disabled === false);

    // Выбираем 1 ТУ
    ev("SEL.tu = new Set(['ТУ-1']); upd(); updatePptxButton();");
    await sleep(250);
    ck('A3. кнопка активна при 1 ТУ', btnPptx.disabled === false && btnPptx.title.includes('выбранному ТУ'), btnPptx.title);

    // Выбираем 3 ТУ
    ev("SEL.tu = new Set(['ТУ-1','ТУ-2','ТУ-3']); upd(); updatePptxButton();");
    await sleep(250);
    ck('A4. кнопка активна при 3 ТУ и title содержит (3)', btnPptx.disabled === false && btnPptx.title.includes('(3)'), btnPptx.title);

    // Проверяем, что exportPresentation открывает модалку подтверждения, а не блокирует алертом
    const alertsBefore = w.__alerts.length;
    await ev('exportPresentation()');
    await sleep(100);
    const modalEl = w.document.getElementById('pptx-confirm-modal');
    const modalTxt = w.document.getElementById('pptx-confirm-text').textContent;
    ck('A5. exportPresentation при 3 ТУ открывает модалку без ошибок',
      modalEl.style.display === 'flex' && modalTxt.includes('3 ТУ') && w.__alerts.length === alertsBefore,
      { disp: modalEl.style.display, modalTxt, alerts: w.__alerts.slice(alertsBefore) });
    ev('closePptxConfirm()');

    // ================= B. Задача 1: План-факт в презентации за выбранный месяц (1 ТУ) =================
    ev("SEL.tu = new Set(['ТУ-1']); document.getElementById('c-w1').value='W44-26'; document.getElementById('c-w2').value='W46-26'; upd();");
    await sleep(250);

    // Переходим на вкладку «План-факт» и выбираем октябрь 2026 (а не последний ноябрь 2026!)
    ev("document.querySelector('[data-tab=\"plan\"]').click()");
    await sleep(300);
    const pfMonthSel = w.document.getElementById('pf-month');
    ck('B1. на вкладке План-факт есть выбор месяцев 2026-10 и 2026-11',
      !!pfMonthSel && Array.from(pfMonthSel.options).map(o => o.value).join(',') === '2026-10,2026-11',
      pfMonthSel ? Array.from(pfMonthSel.options).map(o => o.value) : null);

    // Выбираем 2026-10 через DOM onchange
    ev("(function(){var el=document.getElementById('pf-month');el.value='2026-10';el.dispatchEvent(new Event('change'));})()");
    await sleep(200);
    ck('B2. выбран месяц 2026-10 на вкладке План-факт', ev('S.planMonth') === '2026-10', ev('S.planMonth'));

    const pres1TU_Oct = await ev('(async function(){var p=await buildPresentation(); return p.slides||p._slides||[];})()');
    const sum1TU_Oct = extractSlidesSummary(pres1TU_Oct);
    const pfSlide1 = sum1TU_Oct.find(s => s.text.includes('План-факт ·'));
    const tocSlide1 = sum1TU_Oct.find(s => s.text.includes('Содержание отчёта'));
    const netSlide1 = sum1TU_Oct.find(s => s.text.includes('Сеть — сводные показатели по ТУ'));
    const expectedOctTot1 = ev("(function(){var r=planFact('2026-10','ТУ-1','','');return r.reduce((a,x)=>a+(x.total.planRev||0),0);})()");
    const expectedNovTot1 = ev("(function(){var r=planFact('2026-11','ТУ-1','','');return r.reduce((a,x)=>a+(x.total.planRev||0),0);})()");
    const expectedOctFact1 = ev("(function(){var r=planFact('2026-10','ТУ-1','','');return r.reduce((a,x)=>a+(x.total.factRev||0),0);})()");

    ck('B3. 1 ТУ: УСК НЕ включается в презентацию', !netSlide1);
    ck('B4. 1 ТУ: слайд План-факт построен за выбранный октябрь 2026 (а не Ноябрь)',
      !!pfSlide1 && pfSlide1.text.includes('октябрь 2026') && !pfSlide1.text.includes('ноябрь 2026'),
      pfSlide1 ? pfSlide1.text.slice(0, 200) : 'NO PF SLIDE');
    ck('B5. 1 ТУ: суммы Плана и Факта на слайде совпадают с Октябрём 2026',
      !!pfSlide1 && pfSlide1.text.includes(ev(`fM(${expectedOctTot1})`)) && pfSlide1.text.includes(ev(`fM(${expectedOctFact1})`)) && !pfSlide1.text.includes(ev(`fM(${expectedNovTot1})`)),
      { octPlan: ev(`fM(${expectedOctTot1})`), novPlan: ev(`fM(${expectedNovTot1})`) });
    ck('B6. 1 ТУ: Содержание отчёта тоже показывает выбранный октябрь 2026',
      !!tocSlide1 && tocSlide1.text.includes('октябрь 2026'));

    // Проверяем переключение на ноябрь 2026
    ev("document.querySelector('[data-tab=\"plan\"]').click()");
    await sleep(200);
    ev("(function(){var el=document.getElementById('pf-month');el.value='2026-11';el.dispatchEvent(new Event('change'));})()");
    await sleep(200);
    const pres1TU_Nov = await ev('(async function(){var p=await buildPresentation(); return p.slides||p._slides||[];})()');
    const sum1TU_Nov = extractSlidesSummary(pres1TU_Nov);
    const pfSlide1Nov = sum1TU_Nov.find(s => s.text.includes('План-факт ·'));
    ck('B7. 1 ТУ: при смене месяца на вкладке План-факт на ноябрь 2026 презентация берёт ноябрь 2026',
      !!pfSlide1Nov && pfSlide1Nov.text.includes('ноябрь 2026') && pfSlide1Nov.text.includes(ev(`fM(${expectedNovTot1})`)),
      pfSlide1Nov ? pfSlide1Nov.text.slice(0, 180) : 'NO PF');

    // Проверяем недельный режим на План-факт
    ev("document.querySelector('[data-tab=\"plan\"]').click()");
    await sleep(200);
    ev("(function(){var m=document.getElementById('pf-mode');m.value='week';m.dispatchEvent(new Event('change'));})()");
    await sleep(200);
    ev("(function(){var wk=document.getElementById('pf-week');wk.value='W45-26';wk.dispatchEvent(new Event('change'));})()");
    await sleep(200);
    const pres1TU_Wk = await ev('(async function(){var p=await buildPresentation(); return p.slides||p._slides||[];})()');
    const sum1TU_Wk = extractSlidesSummary(pres1TU_Wk);
    const pfSlide1Wk = sum1TU_Wk.find(s => s.text.includes('План-факт ·'));
    ck('B8. 1 ТУ: недельный режим План-факт отражается в презентации (W45-26 · пропорция, без колонки Прогноз)',
      !!pfSlide1Wk && pfSlide1Wk.text.includes('W45-26') && pfSlide1Wk.text.includes('пропорция') && !pfSlide1Wk.text.includes('Прогноз'),
      pfSlide1Wk ? pfSlide1Wk.text.slice(0, 200) : 'NO PF WK');

    // Возвращаем режим «месяц» и выбираем октябрь 2026 для мульти-ТУ тестов
    ev("(function(){var m=document.getElementById('pf-mode');m.value='month';m.dispatchEvent(new Event('change'));})()");
    await sleep(150);
    ev("(function(){var el=document.getElementById('pf-month');el.value='2026-10';el.dispatchEvent(new Event('change'));})()");
    await sleep(150);

    // ================= C. Задача 2: Несколько ТУ (3 ТУ = 36 объектов) + реальная .pptx и OOXML-проверка =================
    ev("SEL.tu = new Set(['ТУ-1','ТУ-2','ТУ-3']); document.querySelector('[data-tab=\"main\"]').click(); upd();");
    await sleep(300);
    const origTabBefore = ev("document.querySelector('.tab.active')?.dataset.tab");
    const pres3TU = await ev('(async function(){var p=await buildPresentation(); window.__pptx3 = await p.write({outputType:"base64"}); return p.slides||p._slides||[];})()');
    const sum3TU = extractSlidesSummary(pres3TU);
    const allTxt3 = sum3TU.map(s => s.text).join('\n');

    const netSumSlide3 = sum3TU.find(s => s.text.includes('Сеть — сводные показатели по ТУ'));
    const netBarSlide3 = sum3TU.find(s => s.text.includes('Сеть — рейтинг ТУ по выручке и % потерь'));
    const netTopSlide3 = sum3TU.find(s => s.text.includes('Сеть — лучшие и проблемные объекты'));
    const mainTopRev3 = sum3TU.find(s => s.text.includes('Главная — рейтинг объектов — топ-12 по выручке'));
    const mainWorst3 = sum3TU.find(s => s.text.includes('Главная — рейтинг объектов — топ-12 по % потерь'));
    const geMat3 = sum3TU.find(s => s.text.includes('ГЕ — выручка по ТУ и дням'));
    const geComp3 = sum3TU.find(s => s.text.includes('ГЕ — сравнение выручки по неделям (ТУ)'));
    const coffeeMat3 = sum3TU.find(s => s.text.includes('Кофе — чашки по ТУ и дням'));
    const bakComp3 = sum3TU.find(s => s.text.includes('Пекарня — сравнение по штукам (ТУ)'));
    const pfTuSum3 = sum3TU.find(s => s.text.includes('План-факт · октябрь 2026 · сводка по ТУ'));
    const pfObjSlides3 = sum3TU.filter(s => s.text.includes('План-факт · октябрь 2026 · объекты (часть'));
    const clTuSum3 = sum3TU.find(s => s.text.includes('Кластеризация — сводка по ТУ'));
    const clViol3 = sum3TU.find(s => s.text.includes('Кластеризация — объекты с нарушениями'));
    const contactSlide3 = sum3TU[sum3TU.length - 1];

    ck('C1. 3 ТУ: УСК включён — сводная таблица по ТУ содержит ТУ-1/ТУ-2/ТУ-3 и НЕ содержит ТУ-4/ТУ-5',
      !!netSumSlide3 && netSumSlide3.text.includes('ТУ-1') && netSumSlide3.text.includes('ТУ-2') && netSumSlide3.text.includes('ТУ-3') && !netSumSlide3.text.includes('ТУ-4'),
      netSumSlide3 ? netSumSlide3.text.slice(0, 200) : 'NO NET SUM');
    ck('C2. 3 ТУ: есть слайд рейтинга ТУ и лучших/проблемных объектов', !!netBarSlide3 && !!netTopSlide3);
    ck('C3. 3 ТУ (36 объектов > 18): Главная показывает топ-12 по выручке и топ-12 по % потерь', !!mainTopRev3 && !!mainWorst3);
    ck('C4. 3 ТУ: нативные матрицы по ТУ и дням построены (ГЕ и Кофе)', !!geMat3 && !!coffeeMat3);
    ck('C5. 3 ТУ: нативные сравнения недель по ТУ построены (ГЕ выручка и Пекарня штуки)', !!geComp3 && !!bakComp3);
    ck('C6. 3 ТУ: План-факт сводка по ТУ за октябрь 2026 содержит выбранные ТУ и НЕ содержит ТУ-4',
      !!pfTuSum3 && pfTuSum3.text.includes('ТУ-1') && pfTuSum3.text.includes('ТУ-3') && !pfTuSum3.text.includes('ТУ-4') && pfTuSum3.text.includes('ИТОГО'),
      pfTuSum3 ? pfTuSum3.text.slice(0, 200) : 'NO PF TU SUM');

    // Проверяем, что ВСЕ 36 объектов попали на детальные слайды План-факт (36 / 14 = 3 части)
    const pfAllObjTxt3 = pfObjSlides3.map(s => s.text).join('\n');
    let foundStores3 = 0;
    for (let t = 1; t <= 3; t++) for (let s = 1; s <= 12; s++) if (pfAllObjTxt3.includes(`Магазин Т${t}-№${s}`)) foundStores3++;
    let leakedStores3 = 0;
    for (let t = 4; t <= 5; t++) for (let s = 1; s <= 12; s++) if (pfAllObjTxt3.includes(`Магазин Т${t}-№${s}`)) leakedStores3++;
    ck('C7. 3 ТУ: ВСЕ 36 объектов выбраны на слайды План-факт (3 части) без обрезки и без чужих ТУ',
      pfObjSlides3.length === 3 && foundStores3 === 36 && leakedStores3 === 0,
      { parts: pfObjSlides3.length, foundStores3, leakedStores3 });

    ck('C8. 3 ТУ: Кластеризация адаптирована — сводка по ТУ + объекты с нарушениями', !!clTuSum3 && !!clViol3);
    ck('C9. 3 ТУ: финальный слайд содержит контакты ТУ-1..ТУ-3 и НЕ содержит ТУ-4',
      contactSlide3.text.includes('ТУ-1') && contactSlide3.text.includes('Менеджер ТУ-3') && !contactSlide3.text.includes('ТУ-4'));
    ck('C10. 3 ТУ: адекватное число слайдов (<= 70 при 36 объектах и 4 категориях)', sum3TU.length > 20 && sum3TU.length <= 70, sum3TU.length);
    ck('C11. после сборки презентации активная вкладка восстановлена',
      ev("document.querySelector('.tab.active')?.dataset.tab") === origTabBefore);

    // Реальная проверка OOXML .pptx файла через Python zipfile + ElementTree!
    const pptxBuf3 = Buffer.from(ev('window.__pptx3'), 'base64');
    const ooxml3 = validatePptxZip(pptxBuf3, '3tu');
    ck('C12. реальный .pptx (3 ТУ) собран корректно: число slide*.xml совпадает', ooxml3.slides === sum3TU.length, ooxml3);
    ck('C13. реальный .pptx (3 ТУ): нет [object Object] / NaN / undefined в XML', ooxml3.bad_tokens.length === 0, ooxml3.bad_tokens);
    ck('C14. реальный .pptx (3 ТУ): все фигуры/таблицы строго в границах 13.333×7.5 in и таблицы не заходят на футер',
      ooxml3.oob.length === 0 && ooxml3.table_over_footer.length === 0,
      { oob: ooxml3.oob.slice(0, 5), over: ooxml3.table_over_footer.slice(0, 5) });

    // ================= D. Стресс-тест: 12 ТУ × 12 объектов = 144 магазина (Все ТУ) =================
    const lib12 = buildSyntheticLibrary(12, 12, true); // 144 магазина!
    ev('window.__lib12 = ' + JSON.stringify(lib12));
    ev('applyLibraryData(window.__lib12)');
    await sleep(350);
    ev("SEL.tu = new Set(); document.getElementById('c-w1').value='W44-26'; document.getElementById('c-w2').value='W46-26'; S.planMonth='2026-10'; document.querySelector('[data-tab=\"main\"]').click(); upd();");
    await sleep(350);

    const pres12TU = await ev('(async function(){var p=await buildPresentation(); window.__pptx12 = await p.write({outputType:"base64"}); return p.slides||p._slides||[];})()');
    const sum12TU = extractSlidesSummary(pres12TU);
    const pfObjSlides12 = sum12TU.filter(s => s.text.includes('План-факт · октябрь 2026 · объекты (часть'));
    const pfAllObjTxt12 = pfObjSlides12.map(s => s.text).join('\n');
    let foundStores12 = 0;
    for (let t = 1; t <= 12; t++) for (let s = 1; s <= 12; s++) if (pfAllObjTxt12.includes(`Магазин Т${t}-№${s}`)) foundStores12++;
    const clViolSlides12 = sum12TU.filter(s => s.text.includes('Кластеризация — объекты с нарушениями'));
    const netSumSlides12 = sum12TU.filter(s => s.text.includes('Сеть — сводные показатели по ТУ'));
    const netSumTxt12 = netSumSlides12.map(s => s.text).join('\n');
    let foundTUs12 = 0;
    for (let t = 1; t <= 12; t++) if (netSumTxt12.includes(`ТУ-${t}`)) foundTUs12++;
    const contactSlide12 = sum12TU[sum12TU.length - 1];

    ck('D1. 144 объекта (12 ТУ, Все ТУ): сводка по ТУ содержит все 12 ТУ + ИТОГО и укладывается на 1 слайд',
      netSumSlides12.length === 1 && foundTUs12 === 12 && netSumTxt12.includes('ИТОГО'),
      { slides: netSumSlides12.length, foundTUs12 });
    ck('D2. 144 объекта: ВСЕ 144 магазина присутствуют в пагинированном План-факт (11 частей)',
      pfObjSlides12.length === 11 && foundStores12 === 144,
      { parts: pfObjSlides12.length, foundStores12 });
    ck('D3. 144 объекта: Кластеризация нарушений ограничена топ-42 (<= 3 слайда)',
      clViolSlides12.length > 0 && clViolSlides12.length <= 3,
      clViolSlides12.length);
    ck('D4. 144 объекта: финальный слайд корректно показывает «и ещё 2 ТУ»',
      contactSlide12.text.includes('и ещё 2 ТУ'), contactSlide12.text.slice(0, 250));
    ck('D5. 144 объекта: общее число слайдов компактное (<= 95 слайдов вместо 200+)',
      sum12TU.length <= 95, sum12TU.length);

    const pptxBuf12 = Buffer.from(ev('window.__pptx12'), 'base64');
    ev('window.__pptx12 = null; window.__pptx3 = null;');
    const ooxml12 = validatePptxZip(pptxBuf12, '12tu');
    ck('D6. реальный .pptx (144 объекта): валидный OOXML без [object Object]/NaN/undefined, без выхода за границы и без наезда таблиц на футер',
      ooxml12.slides === sum12TU.length && ooxml12.bad_tokens.length === 0 && ooxml12.oob.length === 0 && ooxml12.table_over_footer.length === 0,
      ooxml12);

    // Проверяем, что после экспорта интерактивные вкладки категорий рендерятся полностью (матрицы и детализация на месте)
    ev("document.querySelector('[data-tab=\"ge\"]').click(); upd();");
    await sleep(300);
    const geHtmlAfter = w.document.getElementById('c-ge').innerHTML;
    ck('D7. после экспорта вкладка ГЕ полностью интерактивна (матрицы и детализация присутствуют)',
      geHtmlAfter.includes('Выручка по объектам и дням') && geHtmlAfter.includes('Детализация ГЕ'));
    ev("document.querySelector('[data-tab=\"main\"]').click();");

    // ================= E. Регресс: 2 малых ТУ (8 объектов <= 12) =================
    const libSmall = buildSyntheticLibrary(2, 4, true); // 2 ТУ × 4 объекта = 8 магазинов
    ev('window.__libSmall = ' + JSON.stringify(libSmall));
    ev('applyLibraryData(window.__libSmall)');
    await sleep(300);
    ev("SEL.tu = new Set(['ТУ-1','ТУ-2']); document.querySelector('[data-tab=\"main\"]').click(); upd();");
    await sleep(300);
    const presSmall2 = await ev('(async function(){var p=await buildPresentation(); return p.slides||p._slides||[];})()');
    const sumSmall2 = extractSlidesSummary(presSmall2);
    const allSmallTxt = sumSmall2.map(s => s.text).join('\n');
    ck('E1. 2 малых ТУ (8 объектов): УСК включён, без топ-12 усечения, План-факт имеет сводку по ТУ + 1 слайд всех 8 объектов',
      allSmallTxt.includes('Сеть — сводные показатели по ТУ') &&
      allSmallTxt.includes('План-факт · октябрь 2026 · сводка по ТУ') &&
      allSmallTxt.includes('План-факт · октябрь 2026 · объекты (часть 1/1)') &&
      allSmallTxt.includes('Главная — рейтинг объектов') &&
      !allSmallTxt.includes('Главная — рейтинг объектов — топ-12'),
      { hasNet: allSmallTxt.includes('Сеть — сводные показатели по ТУ'), hasObj: allSmallTxt.includes('Главная — рейтинг объектов') });

    ck('Z1. нет jsdomError', errs.length === 0, errs.slice(0, 5));
  } catch (e) {
    fail++;
    console.error('UNEXPECTED ERROR:', e.stack || e);
  }

  console.log('RESULT pass=' + pass + ' fail=' + fail);
  process.exit(fail ? 1 : 0);
})();
