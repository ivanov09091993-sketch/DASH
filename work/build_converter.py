# -*- coding: utf-8 -*-
# Сборка «Конвертер library 1.0.html» из эталона 3.24.34:
# SheetJS + карта категорий + парсер строк (rebuild) + шифрование — один в один.
import io,re
SRC='3.24.34.html';DST='Конвертер library 1.0.html'
h=io.open(SRC,encoding='utf-8').read()
def span(a,b,inc_b=False):
    i=h.find(a);assert i>=0,a
    j=h.find(b,i+len(a));assert j>i,(a,b)
    return h[i:j+(len(b) if inc_b else 0)]
# 1) SheetJS
m=re.search(r'<script>(\s*/\*! xlsx\.js[\s\S]*?)</script>',h)
XLSX=m.group(1)
# 2) куски ядра — дословно
HELP1=span('function normKey(v)',"function safeSet(k,v){try{localStorage.setItem(k,v)}catch(e){}}",True)
HELP2=span('function toLists(m)','function initCatMap(){')
HELP3=span('const pN=v=>',"const fD=d=>d?d.toISOString().split('T')[0]:'';",True)
HELP4=span('function normalizeCity(v)','function selectMode(mode)')
CRYPTO=span('async function deriveKey(password, salt)','const DEFAULT_CAT_MAP={')
CATMAP=span('const DEFAULT_CAT_MAP={','\n};',True)
REBUILD=span('function rebuild(){','function updateSaveButton(){')
# адаптация rebuild под один смешанный файл
REBUILD=REBUILD.replace("files:{ge:RAW.ge.length,kok:RAW.kok.length,coffee:RAW.coffee.length,others:RAW.others.length,bakery:RAW.bakery.length,tu:RAW.tu.length,cluster:RAW.cluster.length}",
                        "files:{data:RAW.data.length,tu:RAW.tu.length}")
REBUILD=REBUILD.replace("S.cluster=RAW.cluster.map(r=>({'PLU ИД':normKey(pick(r,'PLU ИД')),'PLU':String(pick(r,'PLU')||''),'Тип':String(pick(r,'Тип')||''),'УИ4':String(pick(r,'УИ4')||''),'Ассортиментный кластер':normLower(pick(r,'Ассортиментный кластер'))})).filter(p=>p['PLU ИД']);",
                        "S.cluster=[];")
REBUILD=REBUILD.replace("const all=[...RAW.ge,...RAW.kok,...RAW.coffee,...RAW.others,...RAW.bakery];","const all=RAW.data;")
REBUILD=REBUILD.replace("const week=weekRaw!==undefined&&weekRaw!==null&&weekRaw!==''?normKey(weekRaw):null;",
                        "let week=weekRaw!==undefined&&weekRaw!==null&&weekRaw!==''?normKey(weekRaw):null;if(!week&&date)week=String(isoWeek(date));")
assert 'RAW.ge' not in REBUILD and 'RAW.cluster' not in REBUILD and 'isoWeek(date)' in REBUILD

APP=r'''
/* ===== Конвертер library.json v1.0 — один смешанный Excel + маппинг ТУ + карта категорий ===== */
let CAT_MAP=normalizeCatMap(DEFAULT_CAT_MAP);
try{const ex=JSON.parse(localStorage.getItem('convCatMapExtra')||'null');if(ex&&typeof ex==='object'){const base=JSON.parse(JSON.stringify(CAT_MAP));for(const c in ex){if(!base[c])base[c]={ui3:[],ui3id:[],ui4:[],ui4id:[],plu:[]};for(const t of ['ui3','ui3id','ui4','ui4id','plu'])base[c][t]=(base[c][t]||[]).concat(ex[c][t]||[]);}CAT_MAP=normalizeCatMap(base);}}catch(e){}
const S={tu:{},storeAlias:{},sales:[],weeks:new Set(),cluster:[],diag:null};
const RAW={tu:[],data:[]};
const META={tu:null,data:null,catmap:null};
let WB_DATA=null;
function isoWeek(d){const t=new Date(Date.UTC(d.getFullYear(),d.getMonth(),d.getDate()));const day=(t.getUTCDay()+6)%7;t.setUTCDate(t.getUTCDate()-day+3);const first=new Date(Date.UTC(t.getUTCFullYear(),0,4));const fd=(first.getUTCDay()+6)%7;first.setUTCDate(first.getUTCDate()-fd+3);return 1+Math.round((t-first)/604800000);}
function $(id){return document.getElementById(id)}
function toast(msg,ok){const t=$('toast');t.textContent=msg;t.className='toast '+(ok?'ok':'err');t.style.display='block';clearTimeout(t._h);t._h=setTimeout(()=>t.style.display='none',6000);}
function readWB(file,cb){const r=new FileReader();r.onload=e=>{try{cb(XLSX.read(new Uint8Array(e.target.result),{type:'array',cellDates:true}));}catch(err){toast('Не удалось прочитать '+file.name+': '+err.message,false);}};r.onerror=()=>toast('Ошибка чтения файла '+file.name,false);r.readAsArrayBuffer(file);}
function firstRows(wb){const sh=wb.Sheets[wb.SheetNames[0]];return XLSX.utils.sheet_to_json(sh,{defval:''});}
/* --- карта категорий: форматы как в основном дашборде --- */
function parseCatMapWB(wb){
  const TYPE_LABEL={'PLU ИД':'plu','УИ3':'ui3','УИ 3 ИД':'ui3id','УИ4':'ui4','УИ 4 ИД':'ui4id'};
  const typeOf=t=>t==='УИ3'?'ui3':t==='УИ4'?'ui4':(t==='PLU ИД'||t==='PLU')?'plu':(t==='УИ 3 ИД'||t==='УИ3 ИД')?'ui3id':(t==='УИ 4 ИД'||t==='УИ4 ИД')?'ui4id':null;
  const split=v=>String(v==null?'':v).split(/[\n;,]+/).map(s=>s.trim()).filter(Boolean);
  const map={},unknown=[];let format='';
  const ensure=c=>{if(!map[c])map[c]={ui3:[],ui3id:[],ui4:[],ui4id:[],plu:[]};};
  wb.SheetNames.forEach(sn=>{
    const sh=wb.Sheets[sn];const aoa=XLSX.utils.sheet_to_json(sh,{header:1,defval:''});if(!aoa.length)return;
    const header=(aoa[0]||[]).map(x=>String(x==null?'':x).trim());
    if(DEFAULT_CAT_MAP[sn]&&header.some(x=>TYPE_LABEL[x])){
      format='листы по категориям';ensure(sn);
      header.forEach((hl,ci)=>{const t=TYPE_LABEL[hl];if(!t)return;for(let ri=1;ri<aoa.length;ri++){const v=String(aoa[ri][ci]==null?'':aoa[ri][ci]).trim();if(v)map[sn][t].push(v);}});
      return;
    }
    const rows=XLSX.utils.sheet_to_json(sh,{defval:''});if(!rows.length)return;
    const cols=Object.keys(rows[0]||{});if(!cols.includes('Категория'))return;
    const wide=cols.includes('УИ3')||cols.includes('УИ4')||cols.includes('PLU ИД')||cols.includes('УИ 3 ИД')||cols.includes('УИ 4 ИД');
    format=wide?'списки в ячейках':'построчно';
    rows.forEach(r=>{
      const cat=String(pick(r,'Категория')||'').trim();if(!cat)return;
      if(!DEFAULT_CAT_MAP[cat]){if(!unknown.includes(cat))unknown.push(cat);return;}
      ensure(cat);
      if(wide){map[cat].ui3.push(...split(pick(r,'УИ3')));map[cat].ui3id.push(...split(pick(r,'УИ 3 ИД')));map[cat].ui4.push(...split(pick(r,'УИ4')));map[cat].ui4id.push(...split(pick(r,'УИ 4 ИД')));map[cat].plu.push(...split(pick(r,'PLU ИД')));}
      else{const tk=typeOf(String(pick(r,'Тип')||'').trim());const val=String(pick(r,'Значение')||'').trim();if(val&&tk)map[cat][tk].push(val);}
    });
  });
  return {map,format,unknown};
}
function applyCatMap(map){
  const base=JSON.parse(JSON.stringify(CAT_MAP));for(const c in map)base[c]=map[c];
  CAT_MAP=normalizeCatMap(base);
  try{localStorage.setItem('convCatMapExtra',JSON.stringify(CAT_MAP));}catch(e){}
}
/* --- загрузка файлов --- */
function onTU(inp){const f=inp.files[0];if(!f)return;readWB(wb=>{RAW.tu=firstRows(wb);META.tu=f.name;$('st-tu').textContent='✓ '+f.name+' · '+RAW.tu.length+' строк';$('card-tu').classList.add('done');afterLoad();});inp.value='';}
function onCatMap(inp){const f=inp.files[0];if(!f)return;readWB(wb=>{try{const r=parseCatMapWB(wb);if(!Object.keys(r.map).length)throw new Error('не найдено ни одной известной категории');applyCatMap(r.map);META.catmap=f.name;$('st-catmap').textContent='✓ '+f.name+' · '+Object.keys(r.map).length+' категорий ('+(r.format||'формат')+')'+(r.unknown.length?' · пропущены: '+r.unknown.join(', '):'');$('card-catmap').classList.add('done');toast('Карта категорий загружена: '+Object.keys(r.map).length+' категорий. Добавленные коды запоминаются.',true);afterLoad();}catch(err){toast('Карта категорий: '+err.message,false);}});inp.value='';}
function onData(inp){const f=inp.files[0];if(!f)return;readWB(wb=>{WB_DATA=wb;META.data=f.name;const sel=$('data-sheet');sel.innerHTML='';wb.SheetNames.forEach(sn=>{const o=document.createElement('option');o.value=sn;o.textContent=sn;sel.appendChild(o);});$('sheet-row').style.display=wb.SheetNames.length>1?'flex':'none';parseDataSheet();});inp.value='';}
function parseDataSheet(){if(!WB_DATA)return;const sn=$('data-sheet').value||WB_DATA.SheetNames[0];RAW.data=XLSX.utils.sheet_to_json(WB_DATA.Sheets[sn],{defval:''});$('st-data').textContent='✓ '+META.data+' · лист «'+sn+'» · '+RAW.data.length+' строк';$('card-data').classList.add('done');afterLoad();}
function afterLoad(){if(RAW.tu.length&&RAW.data.length){rebuild();render();$('export-panel').style.display=S.sales.length?'block':'none';}else{$('summary').style.display='none';$('issues').style.display='none';$('export-panel').style.display='none';}}
/* --- сводка и проблемы --- */
function render(){
  const d=S.diag;const sum={};S.sales.forEach(r=>{if(!sum[r.Category])sum[r.Category]={n:0,rev:0,loss:0,sk:0};const s=sum[r.Category];s.n++;s.rev+=r.Revenue;s.loss+=r.LossRub;s.sk+=r.SoldKg;});
  const weeks=[...S.weeks].sort((a,b)=>Number(a)-Number(b));
  let html='<div class="kpis">'
   +'<div class="kpi"><div class="kl">Принято строк</div><div class="kv">'+d.accepted.toLocaleString('ru-RU')+'</div></div>'
   +'<div class="kpi"><div class="kl">Выручка</div><div class="kv">'+fM(d.acceptedRevenue)+'</div></div>'
   +'<div class="kpi"><div class="kl">Объектов</div><div class="kv">'+Object.keys(S.tu).length+'</div></div>'
   +'<div class="kpi"><div class="kl">Недели</div><div class="kv">'+(weeks.join(', ')||'—')+'</div></div>'
   +'<div class="kpi"><div class="kl">Даты</div><div class="kv">'+(d.dateMin?fD(d.dateMin):'—')+' → '+(d.dateMax?fD(d.dateMax):'—')+'</div></div>'
   +'</div>';
  html+='<table class="tbl"><tr><th>Категория</th><th>Строк</th><th>Выручка</th><th>Потери ₽</th><th>ШТ</th></tr>';
  Object.keys(sum).sort((a,b)=>sum[b].rev-sum[a].rev).forEach(c=>{const s=sum[c];html+='<tr><td>'+esc(c)+'</td><td>'+s.n.toLocaleString('ru-RU')+'</td><td>'+fM(s.rev)+'</td><td>'+fM(s.loss)+'</td><td>'+fN(s.sk)+'</td></tr>';});
  html+='</table>';
  html+='<div class="hint">Недели: '+(RAW.data.some(r=>pick(r,'Неделя')!=='')?'из колонки «Неделя»':'посчитаны из дат (ISO, Пн–Вс)')+'. Кластеризация и план не включаются в этот library.json (пустые — не затирают текущие в дашборде).</div>';
  $('sum-body').innerHTML=html;$('summary').style.display='block';
  /* проблемы */
  let ih='';
  const un=d.unrecognized||[];
  if(un.length){
    ih+='<h3>⚠️ Нераспознанные коды ('+un.length+') — строки пропущены</h3><table class="tbl"><tr><th>Код</th><th>Тип</th><th>Строк</th><th>Выручка</th><th>Пример PLU</th><th>Назначить категорию</th></tr>';
    const opts=Object.keys(DEFAULT_CAT_MAP).map(c=>'<option value="'+esc(c)+'">'+esc(c)+'</option>').join('');
    un.forEach(([k,v],i)=>{ih+='<tr><td>'+esc(k)+'</td><td>'+esc(v.from||'—')+'</td><td>'+v.count+'</td><td>'+fM(d.unrecognizedRevenue[k]||0)+'</td><td>'+esc(v.sample)+'</td><td><select id="un-sel-'+i+'" '+(v.from?'':'disabled')+'><option value="">—</option>'+opts+'</select></td></tr>';});
    ih+='</table><button class="btn" onclick="assignUnknown()">Применить назначения и пересчитать</button>';
  }
  if(d.storesNoTU&&d.storesNoTU.length){ih+='<h3>⚠️ Объекты не найдены в маппинге ТУ ('+d.storesNoTU.length+') — строки пропущены</h3><div class="hint">'+d.storesNoTU.map(s=>esc(s)+' ('+d.noTU[s].count+')').join(', ')+'</div>';}
  const denied=Object.values(d.deniedDetail||{});
  if(denied.length){ih+='<h3>ℹ️ Отклонено по флагам ТУ ('+d.skipped.flagDenied+' строк)</h3><table class="tbl"><tr><th>Объект</th><th>Категория</th><th>Флаг в ТУ</th><th>Строк</th><th>Выручка</th></tr>';denied.slice(0,50).forEach(x=>{ih+='<tr><td>'+esc(x.store)+'</td><td>'+esc(x.cat)+'</td><td>'+esc(x.flag||'(пусто)')+'</td><td>'+x.count+'</td><td>'+fM(x.rev)+'</td></tr>';});ih+='</table>';}
  const other=d.skipped.noStore+d.skipped.noDate+d.emptyRows;
  if(other)ih+='<div class="hint">Прочее: пустых строк '+d.emptyRows+', без объекта '+d.skipped.noStore+', без даты '+d.skipped.noDate+'.</div>';
  if(!ih)ih='<div class="hint ok">✅ Все строки распознаны и приняты.</div>';
  $('iss-body').innerHTML=ih;$('issues').style.display='block';
}
function assignUnknown(){
  const un=S.diag.unrecognized||[];let n=0;const extra={};
  un.forEach(([k,v],i)=>{const sel=$('un-sel-'+i);if(!sel||!sel.value||!v.from)return;const c=sel.value;const t=v.from==='УИ4'?'ui4':'ui3';
    if(!CAT_MAP[c])CAT_MAP[c]={ui3:[],ui3id:[],ui4:[],ui4id:[],plu:[]};
    CAT_MAP[c][t].push(k);if(!extra[c])extra[c]={ui3:[],ui3id:[],ui4:[],ui4id:[],plu:[]};extra[c][t].push(k);n++;});
  if(!n){toast('Выберите категорию хотя бы для одного кода (тип УИ3/УИ4).',false);return;}
  CAT_MAP=normalizeCatMap(CAT_MAP);
  try{const old=JSON.parse(localStorage.getItem('convCatMapExtra')||'{}');for(const c in extra){if(!old[c])old[c]={ui3:[],ui3id:[],ui4:[],ui4id:[],plu:[]};for(const t in extra[c])old[c][t]=(old[c][t]||[]).concat(extra[c][t]);}localStorage.setItem('convCatMapExtra',JSON.stringify(old));}catch(e){}
  rebuild();render();toast('Назначено категорий: '+n+'. Пересчитано.',true);
}
const fM=v=>(Math.round(+v||0)).toLocaleString('ru-RU')+' ₽';
const fN=v=>(Math.round(+v||0)).toLocaleString('ru-RU');
/* --- выгрузка library.json --- */
async function doExport(){
  if(!S.sales.length){toast('Нет принятых строк — нечего выгружать.',false);return;}
  const pw=$('pw').value;
  if(!pw||pw.length<4){toast('Пароль должен быть не короче 4 символов.',false);return;}
  let fname=($('fname').value||'library.json').trim();if(!/\.json$/i.test(fname))fname+='.json';
  const btn=$('btn-export');btn.disabled=true;btn.textContent='Шифрую…';
  try{
    const library={version:'1.0',createdAt:new Date().toISOString(),stats:{totalSales:S.sales.length,totalObjects:Object.keys(S.tu).length,totalCities:[...new Set(S.sales.map(s=>s.City).filter(Boolean))].length,totalTUs:[...new Set(S.sales.map(s=>s.TU).filter(Boolean))].length,weeks:[...S.weeks].sort(),totalCluster:0},sales:S.sales,tu:S.tu,cluster:[],weeks:[...S.weeks],diag:S.diag||null,rowLimits:{},catMap:CAT_MAP,plan:{}};
    const jsonStr=JSON.stringify(library);
    const encrypted=await encryptData(jsonStr,pw);
    const check=await decryptData(encrypted,pw);
    if(check!==jsonStr)throw new Error('проверка расшифровки не прошла');
    const finalData={encrypted:true,version:'1.0',createdAt:library.createdAt,algorithm:'AES-256-GCM + PBKDF2',data:encrypted};
    const blob=new Blob([JSON.stringify(finalData,null,2)],{type:'application/json;charset=utf-8'});
    const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download=fname;document.body.appendChild(a);a.click();document.body.removeChild(a);setTimeout(()=>URL.revokeObjectURL(url),1500);
    toast('✅ '+fname+' готов: '+S.sales.length.toLocaleString('ru-RU')+' строк. Открывается в дашборде 3.7.4+ (пароль тот же).',true);
  }catch(err){toast('Ошибка: '+err.message,false);}
  btn.disabled=false;btn.textContent='🔐 Скачать library.json';
}
'''
CSS='''
*{box-sizing:border-box}body{margin:0;font-family:'Segoe UI',system-ui,Arial,sans-serif;background:#f3f4f6;color:#111827}
header{background:linear-gradient(135deg,#667EEA,#764BA2);color:#fff;padding:20px 28px}
header h1{margin:0;font-size:21px}header .sub{opacity:.9;font-size:13px;margin-top:4px}
main{max-width:1100px;margin:22px auto;padding:0 16px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:14px}
.card{background:#fff;border:2px dashed #d1d5db;border-radius:12px;padding:16px;transition:.2s}
.card.done{border-style:solid;border-color:#10b981}
.card h3{margin:0 0 6px;font-size:15px}.card .hint{font-size:12px;color:#6b7280;margin-bottom:10px}
.card input[type=file]{font-size:12px;width:100%}
.card .st{margin-top:8px;font-size:12px;color:#059669;word-break:break-all}
.panel{background:#fff;border-radius:12px;padding:18px;margin-top:16px;box-shadow:0 2px 8px rgba(0,0,0,.06)}
.panel h2{margin:0 0 12px;font-size:17px}.panel h3{font-size:14px;margin:14px 0 8px}
.kpis{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:12px}
.kpi{background:#f9fafb;border:1px solid #e5e7eb;border-radius:10px;padding:10px 14px;min-width:130px}
.kl{font-size:11px;color:#6b7280;text-transform:uppercase;font-weight:700}.kv{font-size:17px;font-weight:700;margin-top:2px}
.tbl{width:100%;border-collapse:collapse;font-size:13px;margin:8px 0}
.tbl th,.tbl td{border-bottom:1px solid #e5e7eb;padding:6px 8px;text-align:left}
.tbl th{background:#f9fafb;font-size:11px;text-transform:uppercase;color:#6b7280}
.hint{font-size:12px;color:#6b7280;margin:8px 0}.hint.ok{color:#059669}
.btn{background:#667EEA;color:#fff;border:none;border-radius:8px;padding:10px 18px;font-size:14px;cursor:pointer;margin-top:8px}
.btn:disabled{opacity:.6;cursor:wait}
.row{display:flex;gap:12px;flex-wrap:wrap;align-items:flex-end}
.field label{display:block;font-size:11px;font-weight:700;text-transform:uppercase;color:#6b7280;margin-bottom:4px}
.field input{border:1px solid #d1d5db;border-radius:8px;padding:9px 12px;font-size:14px}
.toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);padding:12px 20px;border-radius:10px;color:#fff;font-size:14px;max-width:90vw;z-index:99;box-shadow:0 4px 16px rgba(0,0,0,.25)}
.toast.ok{background:#059669}.toast.err{background:#dc2626}
select{border:1px solid #d1d5db;border-radius:6px;padding:4px 6px;font-size:12px}
.note{font-size:12px;color:#6b7280;margin-top:16px;line-height:1.6}
'''
HTML='''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Конвертер library.json v1.0</title>
<style>'''+CSS+'''</style>
</head>
<body>
<header>
<h1>🔄 Конвертер library.json <span style="font-size:13px;opacity:.85">v1.0</span></h1>
<div class="sub">Один смешанный Excel (все категории, коды УИ) + маппинг ТУ + карта категорий → зашифрованный library.json для дашборда. Работает офлайн, ничего не отправляет.</div>
</header>
<main>
<div class="cards">
  <div class="card" id="card-tu"><h3>1️⃣ Маппинг ТУ</h3><div class="hint">Excel как tu.xlsx: объект → ТУ, город, флаги ГЕ / КОК / кафе / Пекарня («да»).</div><input type="file" accept=".xlsx,.xls" onchange="onTU(this)"><div class="st" id="st-tu"></div></div>
  <div class="card" id="card-catmap"><h3>2️⃣ Карта категорий <span style="font-weight:400;color:#6b7280">(необязательно)</span></h3><div class="hint">Экспорт «Категории» из дашборда: лист на категорию (PLU ИД / УИ3 / УИ 3 ИД / УИ4 / УИ 4 ИД). Без файла используется встроенная карта.</div><input type="file" accept=".xlsx,.xls" onchange="onCatMap(this)"><div class="st" id="st-catmap"></div></div>
  <div class="card" id="card-data"><h3>3️⃣ Данные — смешанный Excel</h3><div class="hint">Все категории в одной таблице: PLU, PLU ИД, День, Объект, УИ3/УИ4, коды, Город, Потери, Выручка. Категория определяется по кодам.</div><input type="file" accept=".xlsx,.xls" onchange="onData(this)"><div class="st" id="st-data"></div><div class="row" id="sheet-row" style="display:none;margin-top:8px"><div class="field"><label>Лист с данными</label><select id="data-sheet" onchange="parseDataSheet()"></select></div></div></div>
</div>
<div class="panel" id="summary" style="display:none"><h2>📊 Сводка перед выгрузкой</h2><div id="sum-body"></div></div>
<div class="panel" id="issues" style="display:none"><h2>🔎 Проверка строк</h2><div id="iss-body"></div></div>
<div class="panel" id="export-panel" style="display:none"><h2>🔐 Выгрузка library.json</h2>
<div class="row">
  <div class="field"><label>Пароль (минимум 4 символа)</label><input type="password" id="pw" placeholder="пароль для шифрования"></div>
  <div class="field"><label>Имя файла</label><input type="text" id="fname" value="library.json"></div>
  <button class="btn" id="btn-export" onclick="doExport()">🔐 Скачать library.json</button>
</div>
<div class="hint">Шифрование AES-256-GCM + PBKDF2 (100 000 итераций) — как в дашборде. Перед скачиванием файл проверяется обратной расшифровкой.</div>
</div>
<div class="note">Порядок: загрузите маппинг ТУ и данные (карту категорий — при необходимости). Конвертер разложит строки по категориям по кодам УИ, покажет сводку и нераспознанные коды (им можно назначить категорию — запомнится). Затем пароль → library.json. Файл открывается в эталоне 3.24.34 и во всех зрителях 3.7.4+; план и категории в дашборде не затираются пустыми значениями из этого json.</div>
</main>
<div class="toast" id="toast" style="display:none"></div>
<script>'''+XLSX+'''</script>
<script>
'''+HELP1+'\n'+HELP2+'\n'+HELP3+'\n'+HELP4+'\n'+CRYPTO+'\n'+CATMAP+'\n'+REBUILD+'\n'+APP+'''
</script>
</body>
</html>
'''
io.open(DST,'w',encoding='utf-8').write(HTML)
print('OK',DST,len(HTML))
