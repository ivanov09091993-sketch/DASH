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
const setD=(id,v)=>ev("(function(){var e=document.getElementById('"+id+"');e.value='"+v+"';e.dispatchEvent(new Event('change',{bubbles:true}));})()");
w.addEventListener('load',async()=>{
 try{
  ev("window.html2canvas=function(){return Promise.resolve({toDataURL:function(){return 'data:image/png;base64,x';},width:100,height:100});}");
  w.activateAnalystMode();await sleep(100);
  for(const t of ['ge','kok','coffee','others','tu','cluster']){const b=fs.readFileSync('test/'+t+'.xlsx');w.handleFile({files:[new w.File([b],t+'.xlsx')]},t);};
  await sleep(2200);
  const range=JSON.parse(ev("JSON.stringify((function(){var ds=S.sales.filter(r=>r.Date).map(r=>fD(r.Date)).sort();return [ds[0],ds[ds.length-1]];})())"));
  ck('calendar min/max = data range',ev("document.getElementById('f-from').min")===range[0]&&ev("document.getElementById('f-to').max")===range[1]&&ev("document.getElementById('f-from').max")===range[1]&&ev("document.getElementById('f-to').min")===range[0]);
  const all=ev("getFiltered().length");
  setD('f-from','2025-11-10');await sleep(400);
  const n1=ev("getFiltered().length");
  ck('date from filters',n1<all&&n1>0&&ev("getFiltered().every(r=>fD(r.Date)>='2025-11-10')"));
  setD('f-to','2025-11-11');await sleep(400);
  const n2=ev("getFiltered().length");
  ck('date to filters',n2<n1&&ev("getFiltered().every(r=>fD(r.Date)<='2025-11-11')"));
  setD('f-from','2025-10-01');await sleep(300);
  ck('out-of-range clamped',ev("document.getElementById('f-from').value")===range[0]);
  setD('f-from','');setD('f-to','');await sleep(400);
  ck('clear restores all',ev("getFiltered().length")===all);
  // гибкое сравнение независимо от верхнего периода
  ev("document.getElementById('f-week').value='46';weekMSRefresh();PC.mode='weeks';PC.wA='45';PC.wB='46';renderPeriodComp();");await sleep(400);
  ck('pc week A non-zero under week-46 analysis',ev("getFilteredForComparison().filter(pcPredicate('A')).length")>0);
  const sumA=ev("getFilteredForComparison().filter(pcPredicate('A')).reduce((a,r)=>a+(+r.Revenue||0),0)");
  const pcTxt=ev("document.getElementById('period-comp-body').textContent").replace(/\s+/g,' ');
  ck('pc shows week A totals',sumA>0&&pcTxt.indexOf(ev("fM("+sumA+")").replace(/\s+/g,' '))>=0);
  ev("PC.mode='months';PC.mA='2025-11';PC.mB='2025-11';renderPeriodComp();");await sleep(300);
  ck('pc months independent',ev("getFilteredForComparison().filter(pcPredicate('A')).length")===ev("S.sales.length"));
  // календарь не влияет на сравнение
  setD('f-from','2025-11-10');await sleep(300);
  ev("PC.mode='weeks';PC.wA='45';PC.wB='46';renderPeriodComp();");await sleep(300);
  ck('pc ignores top calendar',ev("getFilteredForComparison().filter(pcPredicate('A')).length")>0);
  setD('f-from','');await sleep(300);
  // регресс: копия для коллег
  ev("(function(){var pm=dataMonths().slice(-1)[0];S.plan[pm]={'Магазин №5':{'Итого':{rev:150000,pct:6}}};syncEmbeddedState();})()");
  const snap=ev("buildDashboardSnapshot()");
  const col=makeDom(snap);const cw=col.w;
  await new Promise(res=>cw.addEventListener('load',res));await sleep(2000);
  ck('colleague mode modal',cw.eval("getComputedStyle(document.getElementById('mode-modal')).display")!=='none');
  ck('colleague analyst hidden',cw.eval("document.getElementById('mode-btn-analyst').style.display")==='none');
  ck('colleague single rlib',cw.eval("document.querySelectorAll('#btn-rlib').length")===1);
  ev("brkResetFiles()");await sleep(300);
  ck('brk reset',ev("S.sales.length")===0);
  console.log('ERRS:',errs.slice(0,6).join(' | ')||'none');
  console.log('RESULT pass='+pass+' fail='+fail);
 }catch(e){console.log('ERR',e.stack||e);console.log('ERRS:',errs.slice(0,6).join(' | ')||'none');console.log('RESULT pass='+pass+' fail='+fail);}
 process.exit(0);
});
