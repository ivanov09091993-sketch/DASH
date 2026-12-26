const fs=require('fs');const {JSDOM,VirtualConsole}=require('jsdom');const nodeCrypto=require('node:crypto');
const vc=new VirtualConsole();const errs=[];
vc.on('jsdomError',e=>errs.push('jsdomError: '+(e.detail&&e.detail.message||e.message)));
const dom=new JSDOM(fs.readFileSync('3.24.35.html','utf8'),{runScripts:'dangerously',pretendToBeVisual:true,url:'file:///x.html',virtualConsole:vc,beforeParse(window){
 const st={};Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>st[k]??null,setItem:(k,v)=>st[k]=String(v),removeItem:k=>delete st[k]}});
 window.ResizeObserver=class{observe(){}unobserve(){}disconnect(){}};window.Path2D=class{moveTo(){}lineTo(){}arc(){}rect(){}closePath(){}};
 window.HTMLCanvasElement.prototype.getContext=function(){const c=this;return new Proxy({},{get(t,p){if(p==='canvas')return c;if(p==='measureText')return()=>({width:10});if(p==='createLinearGradient'||p==='createRadialGradient')return()=>({addColorStop(){}});if(p==='getImageData')return()=>({data:new Uint8ClampedArray(4)});return typeof p==='string'?()=>{}:undefined},set(){return true}})};
 window.HTMLCanvasElement.prototype.toDataURL=()=> 'data:image/png;base64,x';
 window.HTMLElement.prototype.scrollIntoView=function(){};window.scrollTo=function(){};
 window.alert=m=>errs.push('alert: '+m);window.prompt=()=>'1234';window.confirm=()=>true;
 window.URL.createObjectURL=()=>'blob:x';window.URL.revokeObjectURL=()=>{};window.HTMLAnchorElement.prototype.click=function(){};
}});
const w=dom.window;Object.defineProperty(w,'crypto',{configurable:true,value:nodeCrypto.webcrypto});w.TextEncoder=TextEncoder;w.TextDecoder=TextDecoder;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));const ev=s=>w.eval(s);
let pass=0,fail=0;function ck(n,c){if(c){pass++;console.log('PASS',n)}else{fail++;console.log('FAIL',n)}}
w.addEventListener('load',async()=>{
 try{
  ev("window.html2canvas=function(){return Promise.resolve({toDataURL:function(){return 'data:image/png;base64,x';},width:100,height:100});}");
  w.activateAnalystMode();await sleep(100);
  for(const t of ['ge','kok','coffee','others','tu','cluster']){const b=fs.readFileSync('test/'+t+'.xlsx');w.handleFile({files:[new w.File([b],t+'.xlsx')]},t);};
  await sleep(2200);
  const WL=JSON.parse(ev("JSON.stringify([...S.weeks].sort())"));const wA=WL[0],wB=WL[1];
  // сценарий пользователя: анализ = неделя B, сравнение A -> B
  ev("document.querySelector('#ms-week .ms-btn').click()");await sleep(150);
  ev("document.querySelector('#ms-week input[value=\""+wB+"\"]').click()");await sleep(700);
  ck('analysis = week B only',ev("getFiltered().every(r=>String(r.Week)==='"+wB+"')"));
  ev("document.getElementById('c-w1').value='"+wA+"';document.getElementById('c-w2').value='"+wB+"';");
  const compRows=tbl=>ev("(function(){var th=document.querySelector('th[data-net-table=\""+tbl+"\"]');if(!th)return 'NOTBL';var t=th.closest('table');return JSON.stringify([...t.querySelectorAll('tbody tr')].map(tr=>[...tr.children].map(td=>td.textContent.trim())));})()");
  // по ТУ
  ev("NETWORK_STATE.subtab='by-tu';renderNetwork()");await sleep(900);
  const tu=JSON.parse(compRows('byTUComp'));
  ck('byTU comp table present',Array.isArray(tu)&&tu.length>0);
  const tuOk=tu.every(row=>{
    const exp=ev("getNetworkCompData().filter(r=>r.TU==='"+row[0].replace(/'/g,"\\'")+"'&&String(r.Week)==='"+wA+"').reduce((a,r)=>a+(+r.Revenue||0),0)");
    return row[1]===ev("fM("+exp+")");
  });
  ck('byTU week A from base',tuOk&&tu.some(r=>r[1]!==ev("fM(0)")));
  // по городам
  ev("NETWORK_STATE.subtab='by-city';renderNetwork()");await sleep(900);
  const ci=JSON.parse(compRows('byCityComp'));
  ck('byCity comp table present',Array.isArray(ci)&&ci.length>0);
  const ciOk=ci.every(row=>{
    const exp=ev("getNetworkCompData().filter(r=>normalizeCity(r.City)===normalizeCity('"+row[0].replace(/'/g,"\\'")+"')&&String(r.Week)==='"+wA+"').reduce((a,r)=>a+(+r.Revenue||0),0)");
    return row[1]===ev("fM("+exp+")");
  });
  ck('byCity week A from base',ciOk&&ci.some(r=>r[1]!==ev("fM(0)")));
  // кофе KPI = период анализа
  ev("NETWORK_STATE.subtab='by-coffee';renderNetwork()");await sleep(900);
  const cupsB=ev("getFiltered().filter(r=>r.Category==='Кофе').reduce((a,r)=>a+(+r.SoldKg||0),0)");
  const cupsAll=ev("S.sales.filter(r=>r.Category==='Кофе').reduce((a,r)=>a+(+r.SoldKg||0),0)");
  ck('coffee kpi follows analysis',cupsB!==cupsAll&&ev("document.getElementById('c-network').innerHTML").indexOf(ev("fN("+cupsB+")"))>=0);
  // провал в ТУ на обзоре: сравнение объектов из базы
  ev("NETWORK_STATE.subtab='overview';NETWORK_STATE.level='tu';NETWORK_STATE.selectedTU=[...new Set(S.sales.map(r=>r.TU))][0];renderNetwork()");await sleep(900);
  const sumTuA=ev("getNetworkCompData().filter(r=>r.TU===NETWORK_STATE.selectedTU&&String(r.Week)==='"+wA+"').reduce((a,r)=>a+(+r.Revenue||0),0)");
  const ovTxt=ev("(function(){var el=document.getElementById('network-overview-comp-revenue');return el?el.textContent.replace(/\\s+/g,' '):'';})()");
  const expStr=ev("fM("+sumTuA+")");
  ck('overview tu comp week A from base',sumTuA>0&&ovTxt.indexOf(expStr.replace(/\s+/g,' '))>=0);
  // регресс
  ev("NETWORK_STATE.level='network';document.querySelector('#ms-week .ms-a-none').click()");await sleep(700);
  ck('reset all weeks',ev("document.getElementById('f-week').value")==='all');
  ev("document.querySelector('[data-tab=main]').click()");await sleep(900);
  ck('detail plu rows',ev("document.querySelectorAll('#tbl-main tr.d-plu-row').length")>0);
  ev("brkResetFiles()");await sleep(300);
  ck('brk reset',ev("S.sales.length")===0);
  console.log('ERRS:',errs.slice(0,6).join(' | ')||'none');
  console.log('RESULT pass='+pass+' fail='+fail);
 }catch(e){console.log('ERR',e.stack||e);console.log('ERRS:',errs.slice(0,6).join(' | ')||'none');console.log('RESULT pass='+pass+' fail='+fail);}
 process.exit(0);
});
