// Тесты конвертера library 1.2 (авторизовано пользователем r49)
const fs=require('fs');
const {JSDOM}=require('jsdom');
const nodeCrypto=require('crypto');
const XLSX=require('./xlsx_bundle.js');
let pass=0,fail=0;
function ok(name,cond,extra){if(cond){pass++;console.log('PASS',name);}else{fail++;console.log('FAIL',name,extra||'');}}
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
function stubs(w){
  Object.defineProperty(w,'crypto',{value:nodeCrypto.webcrypto,configurable:true});
  w.TextEncoder=require('util').TextEncoder;w.TextDecoder=require('util').TextDecoder;
  w.URL.createObjectURL=b=>{w.__blobs.push(b);return 'blob:'+w.__blobs.length;};
  w.URL.revokeObjectURL=()=>{};
  w.__blobs=[];w.__downloads=[];
  const origClick=w.HTMLAnchorElement.prototype.click;
  w.HTMLAnchorElement.prototype.click=function(){if(this.download){w.__downloads.push({name:this.download,blob:w.__blobs[w.__blobs.length-1]});}else origClick.call(this);};
  w.HTMLCanvasElement.prototype.getContext=()=>({fillRect(){},clearRect(){},getImageData:()=>({data:[]}),putImageData(){},createLinearGradient:()=>({addColorStop(){}}),drawImage(){},save(){},restore(){},translate(){},rotate(){},scale(){},beginPath(){},closePath(){},fill(){},stroke(){},arc(){},moveTo(){},lineTo(){},fillText(){},measureText:()=>({width:10}),setTransform(){}});
  w.HTMLCanvasElement.prototype.toDataURL=()=>'data:image/png;base64,';
  w.ResizeObserver=class{observe(){}unobserve(){}disconnect(){}};
  w.Path2D=class{addPath(){}};
  w.confirm=()=>true;w.prompt=()=>'test1234';
  w.alert=m=>{w.__alerts.push(String(m));};w.__alerts=[];
  w.scrollTo=()=>{};
}
function makeDom(file){
  const html=fs.readFileSync(file,'utf-8');
  const dom=new JSDOM(html,{runScripts:'dangerously',pretendToBeVisual:true,url:'http://localhost/'});
  stubs(dom.window);
  return dom.window;
}
function mkBook(ws,name){const wb=XLSX.utils.book_new();XLSX.utils.book_append_sheet(wb,ws,name);return wb;}
function readRows(t){
  const wb=XLSX.read(fs.readFileSync('test/'+t+'.xlsx'),{type:'buffer',cellDates:true});
  return XLSX.utils.sheet_to_json(wb.Sheets[wb.SheetNames[0]],{defval:''});
}
(async()=>{
  // --- фикстуры ---
  const parts={ge:readRows('ge'),kok:readRows('kok'),coffee:readRows('coffee'),bakery:readRows('bs'),others:readRows('others')};
  const tuRows=readRows('tu');
  console.log('fixture headers ge:',Object.keys(parts.ge[0]||{}).join('|'));
  const header=Object.keys(parts.ge[0]);
  const all=[...parts.ge,...parts.kok,...parts.coffee,...parts.bakery,...parts.others];
  const aoa=[header,...all.map(r=>header.map(k=>{const v=r[k];return v instanceof Date?v:(v==null?'':v);}))];
  const mixedBuf=XLSX.write(mkBook(XLSX.utils.aoa_to_sheet(aoa),'Данные'),{bookType:'xlsx',type:'buffer'});
  const tuBuf=fs.readFileSync('test/tu.xlsx');
  // --- эталон: аналитик с раздельными файлами (золотой стандарт) ---
  const ref=makeDom('3.24.35.html');
  await sleep(1200);
  ref.activateAnalystMode();
  await sleep(400);
  for(const [t,buf] of [['ge',fs.readFileSync('test/ge.xlsx')],['kok',fs.readFileSync('test/kok.xlsx')],['coffee',fs.readFileSync('test/coffee.xlsx')],['bakery',fs.readFileSync('test/bs.xlsx')],['others',fs.readFileSync('test/others.xlsx')],['tu',tuBuf]]){
    ref.handleFile({files:[new ref.File([buf],t+'.xlsx')]},t);
    await sleep(2600);
  }
  const refSales=ref.eval('S').sales,refDiag=ref.eval('S').diag;
  ok('эталон принял строки',refSales.length>0,refSales.length);
  // --- конвертер ---
  const w=makeDom('Конвертер library 1.3.html');
  await sleep(800);
  ok('конвертер: XLSX и карта на месте',typeof w.XLSX==='object'&&!!w.eval('CAT_MAP')['ГЕ']);
  ok('статус-панель видна сразу',w.document.getElementById('status-panel').style.display==='block');
  w.onTU({files:[new w.File([tuBuf],'tu.xlsx')],value:''});
  await sleep(900);
  ok('ТУ прочитан',w.eval('RAW').tu.length===tuRows.length,w.eval('RAW').tu.length);
  w.onData({files:[new w.File([mixedBuf],'mixed.xlsx')],value:''});
  await sleep(1500);
  ok('данные прочитаны',w.eval('RAW').data.length===all.length,w.eval('RAW').data.length+' vs '+all.length);
  ok('строки приняты',w.eval('S').sales.length>0,w.eval('S').sales.length);
  ok('принято столько же, сколько в эталоне',w.eval('S').sales.length===refSales.length,w.eval('S').sales.length+' vs '+refSales.length);
  const sumR=a=>a.reduce((s,r)=>s+r.Revenue,0);
  ok('выручка совпадает с эталоном',Math.abs(sumR(w.eval('S').sales)-sumR(refSales))<0.01,sumR(w.eval('S').sales)+' vs '+sumR(refSales));
  const catCount=a=>{const m={};a.forEach(r=>m[r.Category]=(m[r.Category]||0)+1);return m;};
  ok('категории совпадают',JSON.stringify(catCount(w.eval('S').sales))===JSON.stringify(catCount(refSales)),JSON.stringify(catCount(w.eval('S').sales))+' vs '+JSON.stringify(catCount(refSales)));
  const norm=a=>a.map(r=>JSON.stringify({...r,Date:r.Date?new Date(r.Date).toISOString():null})).sort();
  ok('строки идентичны эталону',JSON.stringify(norm(w.eval('S').sales))===JSON.stringify(norm(refSales)));
  const hasWeekCol=all.some(r=>r['Неделя']!==undefined&&r['Неделя']!=='');
  if(hasWeekCol){ok('недели из колонки совпадают',JSON.stringify([...w.eval('S').weeks].sort())===JSON.stringify([...ref.eval('S').weeks].sort()));}
  else{const d=new Date('2025-11-03T00:00:00Z');ok('ISO-неделя 45 для 2025-11-03',w.isoWeek(d)===45,w.isoWeek(d));}
  ok('кнопка Создать видна и активна',w.document.getElementById('export-panel').style.display==='block'&&!w.document.getElementById('btn-export').disabled);
  // пароль < 4
  w.document.getElementById('pw').value='123';
  await w.doExport();
  ok('пароль <4 отклонён',w.__downloads.length===0);
  // нормальный экспорт
  w.document.getElementById('pw').value='test1234';
  w.document.getElementById('fname').value='conv_test.json';
  await w.doExport();
  ok('файл скачан',w.__downloads.length===1&&w.__downloads[0].name==='conv_test.json',JSON.stringify(w.__downloads.map(d=>d.name)));
  const blob=w.__downloads[0].blob;
  const text=await new Promise(res=>{const r=new w.FileReader();r.onload=()=>res(r.result);r.readAsText(blob);});
  const wrap=JSON.parse(text);
  ok('обёртка encrypted',wrap.encrypted===true&&wrap.version==='1.0'&&!!wrap.data);
  const libJson=await w.decryptData(wrap.data,'test1234');
  const lib=JSON.parse(libJson);
  ok('расшифровка: строки совпадают',lib.sales.length===w.eval('S').sales.length);
  ok('catMap вложен, план пуст',!!lib.catMap&&Object.keys(lib.plan||{}).length===0);
  ok('weeks в library',Array.isArray(lib.weeks)&&lib.weeks.length>0,JSON.stringify(lib.weeks));
  // --- открываем library в эталоне как зритель ---
  const v=makeDom('3.24.35.html');
  await sleep(1200);
  v.activateViewerMode();
  await sleep(300);
  lib.sales.forEach(r=>{if(r.Date)r.Date=new Date(r.Date);});
  v.applyLibraryData(lib);
  await sleep(1500);
  ok('эталон-зритель принял library',v.eval('S').sales.length===lib.sales.length,v.eval('S').sales.length);
  const mainTxt=v.document.getElementById('c-main').textContent.replace(/\s+/g,' ');
  ok('главная отрисовала выручку',mainTxt.includes(Math.round(sumR(lib.sales)).toLocaleString('ru-RU').replace(/\s+/g,' ')),mainTxt.slice(0,120));
  // --- растянутый диапазон: 30 строк, !ref до 1 000 000 ---
  const smallAoa=[header,...all.slice(0,30).map(r=>header.map(k=>{const v=r[k];return v instanceof Date?v:(v==null?'':v);}))];
  const wsSmall=XLSX.utils.aoa_to_sheet(smallAoa);
  wsSmall['!ref']='A1:N1000000';
  const bigRefBuf=XLSX.write(mkBook(wsSmall,'Данные'),{bookType:'xlsx',type:'buffer'});
  const w2=makeDom('Конвертер library 1.3.html');
  await sleep(600);
  w2.onTU({files:[new w2.File([tuBuf],'tu.xlsx')],value:''});
  await sleep(700);
  const t0=Date.now();
  w2.onData({files:[new w2.File([bigRefBuf],'bigref.xlsx')],value:''});
  await sleep(1200);
  const dt=Date.now()-t0;
  ok('растянутый диапазон: 30 строк, не миллион',w2.eval('RAW').data.length===30,w2.eval('RAW').data.length);
  ok('растянутый диапазон обработан быстро (<3с)',dt<3000,dt+'ms');
  ok('растянутый диапазон: строки приняты',w2.eval('S').sales.length>0,w2.eval('S').sales.length);
  // --- нераспознанный код + назначение ---
  const unkRow={...all[0],'PLU ИД':'999999999','PLU':'ТЕСТ НЕИЗВЕСТНЫЙ','УИ3':'НЕИЗВЕСТНАЯ ГРУППА','УИ 3 ИД':'TX0000000','УИ4':'TEST-UNKNOWN','УИ 4 ИД':'TX9999999'};
  const unkAoa=[header,...all.slice(0,10).map(r=>header.map(k=>{const v=r[k];return v instanceof Date?v:(v==null?'':v);})),header.map(k=>{const v=unkRow[k];return v instanceof Date?v:(v==null?'':v);})];
  const unkBuf=XLSX.write(mkBook(XLSX.utils.aoa_to_sheet(unkAoa),'Данные'),{bookType:'xlsx',type:'buffer'});
  const w3=makeDom('Конвертер library 1.3.html');
  await sleep(600);
  w3.onTU({files:[new w3.File([tuBuf],'tu.xlsx')],value:''});
  await sleep(700);
  w3.onData({files:[new w3.File([unkBuf],'unk.xlsx')],value:''});
  await sleep(1200);
  const unKeys=(w3.eval('S').diag.unrecognized||[]).map(x=>x[0]);
  ok('нераспознанный код виден',unKeys.includes('TEST-UNKNOWN'),JSON.stringify(unKeys));
  const idx=(w3.eval('S').diag.unrecognized||[]).findIndex(x=>x[0]==='TEST-UNKNOWN');
  w3.document.getElementById('un-sel-'+idx).value='ГЕ';
  w3.assignUnknown();
  await sleep(300);
  ok('назначение категории сработало',w3.eval('S').sales.some(r=>r.UI4==='TEST-UNKNOWN'&&r.Category==='ГЕ'));
  ok('назначение запомнилось',JSON.parse(w3.localStorage.getItem('convCatMapExtra')||'{}')['ГЕ'].ui4.includes('TEST-UNKNOWN'));
  console.log('RESULT pass='+pass+' fail='+fail);
  process.exit(fail?1:0);
})().catch(e=>{console.error('HARNESS ERROR',e);process.exit(2);});
