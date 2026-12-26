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
w.addEventListener('load',async()=>{
 try{
  ev("window.html2canvas=function(){return Promise.resolve({toDataURL:function(){return 'data:image/png;base64,x';},width:100,height:100});}");
  w.activateAnalystMode();await sleep(100);
  for(const t of ['ge','kok','coffee','others','tu','cluster']){const b=fs.readFileSync('test/'+t+'.xlsx');w.handleFile({files:[new w.File([b],t+'.xlsx')]},t);};
  await sleep(2200);
  const WL=JSON.parse(ev("JSON.stringify([...S.weeks].sort())"));const wA=WL[0],wB=WL[1];
  ck('ms-week widget like objects',ev("!!document.querySelector('#ms-week .ms-btn')&&!!document.querySelector('#ms-week .ms-dd')"));
  ev("document.querySelector('#ms-week .ms-btn').click()");await sleep(200);
  ck('week checkboxes listed',ev("document.querySelectorAll('#ms-week .ms-list input').length")===WL.length);
  ev("document.querySelector('#ms-week input[value=\""+wA+"\"]').click()");await sleep(500);
  ev("document.querySelector('#ms-week input[value=\""+wB+"\"]').click()");await sleep(700);
  ck('two weeks selected value',ev("document.getElementById('f-week').value")===wA+','+wB);
  ck('label shows count',ev("document.querySelector('#ms-week .ms-lbl').textContent").indexOf('2')>=0);
  ck('filter spans both weeks',ev("JSON.stringify([...new Set(getFiltered().map(r=>String(r.Week)))].sort())")===JSON.stringify([wA,wB]));
  ev("document.querySelector('#ms-week input[value=\""+wA+"\"]').click()");await sleep(700);
  ck('one week left',ev("document.getElementById('f-week').value")===wB&&ev("getFiltered().every(r=>String(r.Week)==='"+wB+"')"));
  // сравнение из базы при анализе одной недели
  const sumA=ev("getNetworkCompData().filter(r=>String(r.Week)==='"+wA+"').reduce((a,r)=>a+(+r.Revenue||0),0)");
  ev("document.getElementById('c-w1').value='"+wA+"';document.getElementById('c-w2').value='"+wB+"';upd()");await sleep(700);
  ck('comparison from base',sumA>0&&ev("renderNetworkOverview()").indexOf(ev("fM("+sumA+")"))>=0);
  ev("document.querySelector('#ms-week .ms-a-none').click()");await sleep(700);
  ck('reset = all weeks',ev("document.getElementById('f-week').value")==='all'&&ev("getFiltered().length")===ev("S.sales.length"));
  // загрузка плана только в модалке «План»
  ck('no plan upload on plan-fact tab',ev("!document.getElementById('pf-plan-file')"));
  ev("openPlan()");await sleep(300);
  ck('plan modal has upload',ev("!!document.getElementById('plan-file')"));
  ev("document.getElementById('plan-modal').style.display='none'");
  // кнопка сохранить дашборд: аналитик видит, просмотр нет
  ck('save button visible analyst',ev("document.getElementById('btn-save-dash').style.display")!=='none');
  ev("activateViewerMode()");await sleep(300);
  ck('save button hidden viewer',ev("document.getElementById('btn-save-dash').style.display")==='none');
  ev("activateAnalystMode()");await sleep(300);
  // вшивание плана и категорий
  ev("(function(){var pm=dataMonths().slice(-1)[0];S.plan[pm]={'Магазин №5':{'КОК':{rev:100000,pct:5},'Итого':{rev:150000,pct:6}}};CAT_MAP['Пекарня'].ui4id=(CAT_MAP['Пекарня'].ui4id||[]).concat(['999999']);syncEmbeddedState();})()");
  const serialized=ev("(function(){syncEmbeddedState();var c=document.documentElement.cloneNode(true);return '<!DOCTYPE html>\\n'+c.outerHTML;})()");
  const col=makeDom(serialized);const cw=col.w;
  await new Promise(res=>cw.addEventListener('load',res));await sleep(2500);
  const cev=s=>cw.eval(s);
  ck('colleague sees plan',cev("Object.keys(S.plan||{}).length")>0&&cev("(function(){var pm=Object.keys(S.plan)[0];return S.plan[pm]['Магазин №5']['КОК'].rev;})()")===100000);
  ck('colleague sees catmap',cev("JSON.stringify(CAT_MAP)").indexOf('999999')>=0);
  ck('colleague no errors',col.errs.filter(e=>!/alert:/.test(e)).length===0);
  // регресс
  ev("document.querySelector('[data-tab=main]').click()");await sleep(1000);
  ck('detail plu rows',ev("document.querySelectorAll('#tbl-main tr.d-plu-row').length")>0);
  const nSlides=await ev("(async function(){var p=await buildPresentation();window.__ss=p.slides||p._slides||[];return window.__ss.length;})()");
  ck('presentation builds',nSlides>0);
  const slideTxt=ev("(function(){var out='';(window.__ss||[]).forEach(function(s){var t='';(s._slideObjects||[]).forEach(function(o){t+=JSON.stringify(o);});if(t.indexOf('План-факт')>=0)out=t;});return out;})()");
  const expFact=ev("S.sales.reduce((a,r)=>a+(+r.Revenue||0),0)");
  ck('plan slide non-zero',slideTxt.length>0&&slideTxt.indexOf(ev("fM("+expFact+")"))>=0);
  for(const tab of ['network','plan']){ev("document.querySelector('[data-tab="+tab+"]').click()");await sleep(900);
    ck('tab '+tab,ev("document.getElementById('panel-"+tab+"').classList.contains('active')"));}
  ev("brkResetFiles()");await sleep(300);
  ck('brk reset',ev("S.sales.length")===0);
  console.log('ERRS:',errs.slice(0,6).join(' | ')||'none');
  console.log('RESULT pass='+pass+' fail='+fail);
 }catch(e){console.log('ERR',e.stack||e);console.log('ERRS:',errs.slice(0,6).join(' | ')||'none');console.log('RESULT pass='+pass+' fail='+fail);}
 process.exit(0);
});
