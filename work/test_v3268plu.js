const fs=require('fs');const {JSDOM,VirtualConsole}=require('jsdom');const nodeCrypto=require('node:crypto');
function makeDom(html){
 const vc=new VirtualConsole();const errs=[];
 vc.on('jsdomError',e=>errs.push('jsdomError: '+(e.detail&&e.detail.message||e.message)));
 const dom=new JSDOM(html,{runScripts:'dangerously',pretendToBeVisual:true,url:'file:///x.html',virtualConsole:vc,beforeParse(window){
  const st={};Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>st[k]??null,setItem:(k,v)=>st[k]=String(v),removeItem:k=>delete st[k]}});
  window.ResizeObserver=class{observe(){}unobserve(){}disconnect(){}};window.Path2D=class{moveTo(){}lineTo(){}arc(){}rect(){}closePath(){}};
  window.HTMLCanvasElement.prototype.getContext=function(){const c=this;return new Proxy({},{get(t,p){if(p==='canvas')return c;if(p==='measureText')return()=>({width:10});if(p==='createLinearGradient'||p==='createRadialGradient')return()=>({addColorStop(){}});if(p==='getImageData')return()=>({data:new Uint8ClampedArray(4)});return typeof p==='string'?()=>{}:undefined},set(){return true}})};
  window.HTMLCanvasElement.prototype.toDataURL=()=> 'data:image/png;base64,x';
  window.HTMLElement.prototype.scrollIntoView=function(){};window.scrollTo=function(){};
  window.alert=m=>errs.push('alert: '+m);window.prompt=()=>'1234';window.confirm=()=>true;
  window.URL.createObjectURL=()=>'blob:x';window.URL.revokeObjectURL=()=>{};window.HTMLAnchorElement.prototype.click=function(){};
 }});
 const w=dom.window;Object.defineProperty(w,'crypto',{configurable:true,value:nodeCrypto.webcrypto});w.TextEncoder=TextEncoder;w.TextDecoder=TextDecoder;
 return {w,errs};
}
const {w,errs}=makeDom(fs.readFileSync('3.24.35.html','utf8'));
const sleep=ms=>new Promise(r=>setTimeout(r,ms));const ev=s=>w.eval(s);
let pass=0,fail=0;function ck(n,c){if(c){pass++;console.log('PASS',n)}else{fail++;console.log('FAIL',n)}}
const norm=s=>String(s).replace(/\s+/g,' ');
const setD=(id,v)=>ev("(function(){var e=document.getElementById('"+id+"');e.value='"+v+"';e.dispatchEvent(new Event('change',{bubbles:true}));})()");
w.addEventListener('load',async()=>{
 try{
  ev("window.html2canvas=function(){return Promise.resolve({toDataURL:function(){return 'data:image/png;base64,x';},width:100,height:100});}");
  w.activateAnalystMode();await sleep(100);
  for(const t of ['ge','kok','coffee','others','tu','cluster']){const b=fs.readFileSync('test/'+t+'.xlsx');w.handleFile({files:[new w.File([b],t+'.xlsx')]},t);}
  {const b=fs.readFileSync('test/bs.xlsx');w.handleFile({files:[new w.File([b],'bs.xlsx')]},'bakery');}
  await sleep(2800);
  // фикстура xlsx даёт категорию «Выпечка»; в реальных library.json пекарня = «Пекарня»
  ev("S.sales.forEach(function(r){if(r.Category==='Выпечка')r.Category='Пекарня';});_filterCache.clear();upd()");await sleep(700);
  const WL=JSON.parse(ev("JSON.stringify([...S.weeks].sort())"));const wA=WL[0],wB=WL[1];
  ev("document.getElementById('c-w1').value='"+wA+"';document.getElementById('c-w2').value='"+wB+"';upd()");await sleep(700);
  ev("document.querySelector('[data-tab=\"bakery\"]').click()");await sleep(1100);
  ck('bakery PLU block appears with weeks selected',ev("!!document.getElementById('plu-card-bakery')"));
  const txt=norm(ev("document.getElementById('plu-card-bakery').textContent"));
  ck('renamed labels: Сопоставимые / только B / только A',txt.indexOf('Сопоставимые')>=0&&txt.indexOf('только B')>=0&&txt.indexOf('только A')>=0);
  ck('badge сопоставимые in table',ev("[...document.querySelectorAll('#plu-card-bakery .plu-badge')].some(b=>b.textContent.indexOf('сопоставимые')>=0)"));
  ck('movement block ₽ and ШТ',txt.indexOf('Движение ассортимента')>=0&&txt.indexOf('В деньгах')>=0&&txt.indexOf('В штуках')>=0);
  ck('loss ₽ columns present',ev("document.getElementById('tbl-plu-bakery').textContent").indexOf('Потери ₽')>=0);
  ck('bakery rows non-empty',ev("pluSt('bakery').rows.length")>0);
  // синтетические PLU: нулевой (только списания), новинка (только B), выведенный (только A), сопоставимый
  ev("(function(){var mk=function(w,d,id,name,rev,sk,lr){return {Store:'Магазин №5',City:'Волгоград',TU:'ТУ-1',Week:w,Date:new Date(d),Category:'Пекарня',PLU_ID:id,PLU_Name:name,Revenue:rev,SoldKg:sk,LossRub:lr,LossKg:0};};"
   +"S.sales.push(mk('45','2025-11-05','Z-0','Нулевой тест',0,0,300));S.sales.push(mk('46','2025-11-12','Z-0','Нулевой тест',0,0,400));"
   +"S.sales.push(mk('46','2025-11-12','N-1','Новинка тест',500,20,30));"
   +"S.sales.push(mk('45','2025-11-05','O-1','Выведен тест',400,15,20));"
   +"S.sales.push(mk('45','2025-11-05','C-1','Сопоставимый тест',1000,40,50));S.sales.push(mk('46','2025-11-12','C-1','Сопоставимый тест',1200,50,40));"
   +"_filterCache.clear();upd();})()");await sleep(1000);
  ck('zero PLU visible when included',ev("pluSt('bakery').rows.some(r=>r.id==='Z-0')")&&norm(ev("document.getElementById('tbl-plu-bakery').textContent")).indexOf('Нулевой тест')>=0);
  ck('zero PLU shows loss ₽ 300/400',norm(ev("document.getElementById('tbl-plu-bakery').textContent")).indexOf(norm(ev("fM(300)")))>=0&&norm(ev("document.getElementById('tbl-plu-bakery').textContent")).indexOf(norm(ev("fM(400)")))>=0);
  ck('new-only PLU badge новинка',ev("(function(){var tr=document.querySelector('#tbl-plu-bakery tr[data-status=\"new\"]');return !!tr&&tr.textContent.indexOf('Новинка тест')>=0;})()"));
  ck('out-only PLU badge выведен',ev("(function(){var tr=document.querySelector('#tbl-plu-bakery tr[data-status=\"out\"]');return !!tr&&tr.textContent.indexOf('Выведен тест')>=0;})()"));
  ck('comparable PLU status both',ev("pluSt('bakery').rows.filter(r=>r.id==='C-1')[0].status")==='both');
  const txt2=norm(ev("document.getElementById('plu-card-bakery').textContent"));
  ck('analytics text: новинки + / выведенные − / сопоставимые',txt2.indexOf('новинки +')>=0&&txt2.indexOf('выведенные −')>=0&&txt2.indexOf('сопоставимые')>=0);
  const cntBefore=ev("pluSt('bakery').rows.filter(r=>r.status!=='new').length");
  ev("setPluZero('bakery',false)");await sleep(400);
  ck('uncheck zero removes zero PLU everywhere',!ev("pluSt('bakery').rows.some(r=>r.id==='Z-0')")&&norm(ev("document.getElementById('tbl-plu-bakery').textContent")).indexOf('Нулевой тест')<0);
  ck('KPI recounted without zeros',ev("pluSt('bakery').rows.filter(r=>r.status!=='new').length")===cntBefore-1);
  ev("setPluZero('bakery',true)");await sleep(400);
  ck('recheck zero restores PLU',ev("pluSt('bakery').rows.some(r=>r.id==='Z-0')"));
  ev("togglePlu('bakery')");await sleep(150);
  ck('collapse hides body + persists',ev("document.getElementById('plu-body-bakery').style.display")==='none'&&ev("safeGet('pluCompOpen_bakery')")==='0');
  ev("togglePlu('bakery')");await sleep(150);
  ck('expand restores body',ev("document.getElementById('plu-body-bakery').style.display")!=='none');
  ev("setPluFilter('bakery','new')");await sleep(200);
  ck('chip filter new only',ev("[...document.querySelectorAll('#tbl-plu-bakery tbody tr[data-status]')].every(tr=>tr.getAttribute('data-status')==='new')"));
  ev("setPluFilter('bakery','all');pluSt('bakery').search='Новинка';refreshPlu('bakery')");await sleep(200);
  ck('search by name',ev("document.querySelectorAll('#tbl-plu-bakery tbody tr[data-status]').length")===1&&norm(ev("document.getElementById('tbl-plu-bakery').textContent")).indexOf('Новинка тест')>=0);
  ev("pluSt('bakery').search='';sortPlu('bakery','aRev')");await sleep(200);
  ck('sort by aRev works',ev("pluSt('bakery').sort.key")==='aRev'&&ev("document.querySelectorAll('#tbl-plu-bakery tbody tr[data-status]').length")>0);
  // независимость от верхнего периода/календаря
  ev("document.getElementById('f-week').value='"+wB+"';upd()");await sleep(800);
  setD('f-from','2025-11-10');await sleep(500);
  ck('block independent of analysis week & calendar',ev("pluSt('bakery').rows.some(r=>r.aRev>0)")&&ev("pluSt('bakery').rows.some(r=>r.bRev>0)"));
  ev("document.getElementById('f-week').value='all';upd()");setD('f-from','');await sleep(600);
  // ГЕ и КОК
  ev("document.querySelector('[data-tab=\"ge\"]').click()");await sleep(1100);
  ck('GE PLU block appears',ev("!!document.getElementById('plu-card-ge')")&&ev("pluSt('ge').rows.length")>0);
  ev("document.querySelector('[data-tab=\"kok\"]').click()");await sleep(1100);
  ck('KOK PLU block appears',ev("!!document.getElementById('plu-card-kok')")&&ev("pluSt('kok').rows.length")>0);
  ck('GE/KOK renamed labels too',norm(ev("document.getElementById('plu-card-kok').textContent")).indexOf('Сопоставимые')>=0);
  console.log('jsdom errors:',errs.length);errs.slice(0,5).forEach(e=>console.log(' ',e.slice(0,160)));
  console.log('RESULT pass='+pass+' fail='+fail);process.exit(fail?1:0);
 }catch(e){console.error('FATAL',e);console.log('RESULT pass='+pass+' fail='+(fail+1));process.exit(1);}
});
