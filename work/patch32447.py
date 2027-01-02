# -*- coding: utf-8 -*-
# 3.24.46 -> 3.24.47 :
# 1) Слайд «План-факт» в презентации использует выбранный на вкладке «План-факт» месяц
#    (S.planMonth / #pf-month; при недельном режиме — выбранную неделю), а не всегда последний месяц данных.
# 2) Экспорт презентации PowerPoint при выборе нескольких ТУ (и при «Все ТУ»):
#    - кнопка «Презентация» активна для 1 ТУ, нескольких ТУ и всех ТУ (при наличии данных);
#    - для нескольких ТУ добавляется раздел «Сеть (УСК)» (сводная таблица по ТУ, динамика по неделям,
#      векторный рейтинг ТУ, лучшие/проблемные объекты);
#    - адаптивное отображение большого числа объектов без гигантских скриншотов и молчаливой обрезки:
#      * рейтинги объектов: при >18 объектах — топ-12 по выручке + топ-12 проблемных по % потерь с метками ТУ;
#      * матрицы и сравнения недель: при >12 объектах — нативные таблицы PowerPoint в разрезе ТУ и дней/недель
#        + топ роста и падения объектов; capturePanelClean защищён от превышения лимита высоты canvas;
#      * «План-факт» при нескольких ТУ: сводка по каждому ТУ + полная постраничная детализация по всем объектам;
#      * «Кластеризация» при >15 объектах: сводка по ТУ + проблемные объекты с нарушениями;
#      * титульный, содержание (адаптивный шаг строк для 8 разделов) и финальный слайд контактов ТУ адаптированы под несколько ТУ;
# 3) обновлены встроенная справка, версия 3.24.47 и «Что нового в 3.24.47».
SRC = '3.24.46.html'
DST = '3.24.47.html'
h = open(SRC, encoding='utf-8').read()
orig = len(h)


def rep(old, new, n=1):
    global h
    c = h.count(old)
    assert c == n, f'Expected {n} occurrences, got {c}: {old[:120]!r}'
    h = h.replace(old, new)


# ---------- 1. Кнопка презентации в шапке: изначально disabled до загрузки данных ----------
rep(
    '<button class="btn-page-export btn-pptx" id="btn-pptx" onclick="exportPresentation()" title="Сформировать презентацию PowerPoint по текущим фильтрам"><i class="fas fa-file-powerpoint"></i> Презентация</button>',
    '<button class="btn-page-export btn-pptx" id="btn-pptx" onclick="exportPresentation()" disabled style="opacity:0.45;cursor:not-allowed" title="Загрузите данные для формирования презентации"><i class="fas fa-file-powerpoint"></i> Презентация</button>'
)

# ---------- 2. Защита высоты canvas и опция исключения блоков в capturePanelClean ----------
rep(
    """async function capturePanelClean(panel){
  if(!panel)throw new Error('Нет активной панели');
  if(typeof html2canvas==='undefined')throw new Error('Библиотека снимков не загружена.');
  const dark=document.body.classList.contains('dark');
  const bg=dark?'#0b1220':'#f5f7fa';
  const pad=20;
  const panelWidth=Math.max(1400,panel.scrollWidth||panel.offsetWidth||1400);
  const replacements=[];
  panel.querySelectorAll('canvas').forEach(canvas=>{
    try{
      try{const ch=(typeof Chart!=='undefined'&&Chart.getChart)?Chart.getChart(canvas):null;if(ch){ch.stop();ch.update('none');}}catch(e){}
      const dataURL=canvas.toDataURL('image/png');
      if(!dataURL||dataURL==='data:,')return;
      const img=document.createElement('img');
      img.src=dataURL;
      img.style.cssText=`width:${canvas.offsetWidth||canvas.width||300}px;height:${canvas.offsetHeight||canvas.height||150}px;display:block;`;
      canvas.style.display='none';
      canvas.parentNode.insertBefore(img,canvas.nextSibling);
      replacements.push({canvas,img});
    }catch(e){}
  });
  await Promise.all(replacements.map(({img})=>img.decode?img.decode().catch(()=>{}):Promise.resolve()));
  await new Promise(r=>setTimeout(r,250));
  const renderDiv=document.createElement('div');
  renderDiv.style.cssText=`position:fixed;top:-10000px;left:-10000px;background:${bg};padding:${pad}px;width:${panelWidth}px;font-family:'Segoe UI',system-ui,sans-serif;`;
  const detachers=[...panel.querySelectorAll('.table-card')].filter(tc=>{const h3=tc.querySelector('h3');return h3&&/Детализация по товарам/i.test(h3.textContent);}).map(tc=>{const ph=document.createComment('detail-detached');tc.parentNode.replaceChild(ph,tc);return {tc,ph};});
  const clone=panel.cloneNode(true);
  clone.style.cssText='display:block;width:100%;box-sizing:border-box;';
  const exclude='.attention-panel,.data-check,.info-panel,.cluster-settings,.diag,.network-subtabs,.breadcrumbs,.ms-dd,button,input,select';
  clone.querySelectorAll(exclude).forEach(el=>{el.style.display='none';});
  clone.querySelectorAll('.table-card').forEach(tc=>{const h3=tc.querySelector('h3');if(h3&&/Детализация по товарам/i.test(h3.textContent))tc.remove();});
  clone.querySelectorAll('th').forEach(th=>{th.style.position='static';});
  clone.querySelectorAll('tr').forEach(tr=>{tr.style.filter='none';});
  clone.querySelectorAll('.cluster-store-block').forEach(b=>b.classList.add('open'));
  clone.querySelectorAll('.cluster-ok-wrap').forEach(w=>w.classList.remove('open'));
  renderDiv.appendChild(clone);
  document.body.appendChild(renderDiv);
  const raw={charts:{},tables:[],weeks:[],stores:[],kpi:null,comp:null,summary:null};
  let canvas;
  try{
    const cr=clone.getBoundingClientRect();
    const R=el=>{const r=el.getBoundingClientRect();return {x:pad+(r.left-cr.left),y:pad+(r.top-cr.top),w:r.width,h:r.height};};
    const kpi=clone.querySelector('.kpi-grid');if(kpi)raw.kpi=R(kpi);
    const comp=clone.querySelector('.comp-grid');if(comp)raw.comp=R(comp);
    const sum=clone.querySelector('#cluster-summary-block');if(sum)raw.summary=R(sum);
    clone.querySelectorAll('.chart-card').forEach(card=>{const cv=card.querySelector('canvas');if(cv&&cv.id)raw.charts[cv.id]=R(card);});
    clone.querySelectorAll('.table-card').forEach(tc=>{const h3=tc.querySelector('h3');raw.tables.push({region:R(tc),title:h3?h3.textContent:''});});
    clone.querySelectorAll('.week-comp-wrap').forEach(w=>{raw.weeks.push({region:R(w),text:w.textContent.slice(0,120)});});
    clone.querySelectorAll('.cluster-store-block').forEach(sb=>{const h3=sb.querySelector('.cluster-store-header h3');raw.stores.push({region:R(sb),title:h3?h3.textContent.trim():'Объект'});});
    canvas=await html2canvas(renderDiv,{scale:1.5,backgroundColor:bg,useCORS:true,allowTaint:true,logging:false,width:panelWidth+pad*2,height:renderDiv.scrollHeight,windowWidth:panelWidth+pad*2,windowHeight:renderDiv.scrollHeight,scrollX:0,scrollY:0});""",
    """async function capturePanelClean(panel,opts){
  if(!panel)throw new Error('Нет активной панели');
  if(typeof html2canvas==='undefined')throw new Error('Библиотека снимков не загружена.');
  const o=opts||{};
  const dark=document.body.classList.contains('dark');
  const bg=dark?'#0b1220':'#f5f7fa';
  const pad=20;
  const panelWidth=Math.max(1400,panel.scrollWidth||panel.offsetWidth||1400);
  const replacements=[];
  panel.querySelectorAll('canvas').forEach(canvas=>{
    try{
      try{const ch=(typeof Chart!=='undefined'&&Chart.getChart)?Chart.getChart(canvas):null;if(ch){ch.stop();ch.update('none');}}catch(e){}
      const dataURL=canvas.toDataURL('image/png');
      if(!dataURL||dataURL==='data:,')return;
      const img=document.createElement('img');
      img.src=dataURL;
      img.style.cssText=`width:${canvas.offsetWidth||canvas.width||300}px;height:${canvas.offsetHeight||canvas.height||150}px;display:block;`;
      canvas.style.display='none';
      canvas.parentNode.insertBefore(img,canvas.nextSibling);
      replacements.push({canvas,img});
    }catch(e){}
  });
  await Promise.all(replacements.map(({img})=>img.decode?img.decode().catch(()=>{}):Promise.resolve()));
  await new Promise(r=>setTimeout(r,250));
  const renderDiv=document.createElement('div');
  renderDiv.style.cssText=`position:fixed;top:-10000px;left:-10000px;background:${bg};padding:${pad}px;width:${panelWidth}px;font-family:'Segoe UI',system-ui,sans-serif;`;
  const detachers=[...panel.querySelectorAll('.table-card')].filter(tc=>{const h3=tc.querySelector('h3');return h3&&/Детализация по товарам/i.test(h3.textContent);}).map(tc=>{const ph=document.createComment('detail-detached');tc.parentNode.replaceChild(ph,tc);return {tc,ph};});
  const clone=panel.cloneNode(true);
  clone.style.cssText='display:block;width:100%;box-sizing:border-box;';
  const exclude='.attention-panel,.data-check,.info-panel,.cluster-settings,.diag,.network-subtabs,.breadcrumbs,.ms-dd,button,input,select'+(o.excludeSelector?','+o.excludeSelector:'');
  clone.querySelectorAll(exclude).forEach(el=>{el.style.display='none';});
  clone.querySelectorAll('.table-card').forEach(tc=>{const h3=tc.querySelector('h3');if(h3&&/Детализация по товарам/i.test(h3.textContent))tc.remove();});
  clone.querySelectorAll('th').forEach(th=>{th.style.position='static';});
  clone.querySelectorAll('tr').forEach(tr=>{tr.style.filter='none';});
  clone.querySelectorAll('.cluster-store-block').forEach(b=>b.classList.add('open'));
  clone.querySelectorAll('.cluster-ok-wrap').forEach(w=>w.classList.remove('open'));
  renderDiv.appendChild(clone);
  document.body.appendChild(renderDiv);
  const raw={charts:{},tables:[],weeks:[],stores:[],kpi:null,comp:null,summary:null};
  let canvas;
  try{
    const cr=clone.getBoundingClientRect();
    const R=el=>{const r=el.getBoundingClientRect();return {x:pad+(r.left-cr.left),y:pad+(r.top-cr.top),w:r.width,h:r.height};};
    const kpi=clone.querySelector('.kpi-grid');if(kpi)raw.kpi=R(kpi);
    const comp=clone.querySelector('.comp-grid');if(comp)raw.comp=R(comp);
    const sum=clone.querySelector('#cluster-summary-block');if(sum)raw.summary=R(sum);
    clone.querySelectorAll('.chart-card').forEach(card=>{const cv=card.querySelector('canvas');if(cv&&cv.id)raw.charts[cv.id]=R(card);});
    clone.querySelectorAll('.table-card').forEach(tc=>{const h3=tc.querySelector('h3');raw.tables.push({region:R(tc),title:h3?h3.textContent:''});});
    clone.querySelectorAll('.week-comp-wrap').forEach(w=>{raw.weeks.push({region:R(w),text:w.textContent.slice(0,120)});});
    clone.querySelectorAll('.cluster-store-block').forEach(sb=>{const h3=sb.querySelector('.cluster-store-header h3');raw.stores.push({region:R(sb),title:h3?h3.textContent.trim():'Объект'});});
    const safeScale=Math.min(1.5,14000/Math.max(1,renderDiv.scrollHeight));
    canvas=await html2canvas(renderDiv,{scale:safeScale,backgroundColor:bg,useCORS:true,allowTaint:true,logging:false,width:panelWidth+pad*2,height:renderDiv.scrollHeight,windowWidth:panelWidth+pad*2,windowHeight:renderDiv.scrollHeight,scrollX:0,scrollY:0});"""
)

# ---------- 3. Хелперы презентации + полный обновлённый buildPresentation / updatePptxButton / exportPresentation / runPresentation ----------
OLD_PRES_START = "async function buildPresentation(){"
OLD_PRES_END = """async function runPresentation(){
  showLoading('Формирую презентацию…','Собираю слайды по вкладкам');
  try{
    await nextFrame();
    const pptx=await buildPresentation();
    const fileName='Аналитический_отчёт_'+new Date().toISOString().split('T')[0]+'.pptx';
    await pptx.writeFile({fileName});
    hideLoading();
    alert('Презентация сохранена: '+fileName);
  }catch(err){hideLoading();alert('Не удалось создать презентацию: '+err.message);}
}"""

s_idx = h.find(OLD_PRES_START)
e_idx = h.find(OLD_PRES_END)
assert s_idx != -1 and e_idx != -1 and h.count(OLD_PRES_START) == 1 and h.count(OLD_PRES_END) == 1, (s_idx, e_idx)
e_idx += len(OLD_PRES_END)
OLD_PRES_BLOCK = h[s_idx:e_idx]

NEW_PRES_BLOCK = r"""function pptxTrim(s,n){s=String(s==null?'':s);return s.length>n?s.slice(0,Math.max(1,n-1))+'…':s;}
function pptxShortNum(n,isMoney){
  const v=+n||0;if(!v)return '—';
  const a=Math.abs(v),sgn=v<0?'-':'';
  let s;
  if(a>=1e6)s=(a/1e6).toFixed(1).replace(/\.0$/,'')+'М';
  else if(a>=1e4)s=Math.round(a/1e3)+'к';
  else s=Math.round(a).toLocaleString('ru-RU');
  return sgn+s+(isMoney?' ₽':'');
}
function pptxLossColor(pct){return pct<3?'10B981':pct<6?'F59E0B':'EF4444';}
function pptxCompColor(pct){return pct>=90?'10B981':pct>=70?'F59E0B':'EF4444';}
function pptxPctDelta(v,isLoss){
  const up=v>=0;
  const good=isLoss?!up:up;
  return {text:(up?'▲ +':'▼ −')+Math.abs(v).toFixed(1)+'%',options:{color:good?'10B981':'EF4444',bold:true}};
}
function getPresentationSelectedTUs(){
  if(SEL.tu.size>0)return [...SEL.tu].sort((a,b)=>String(a).localeCompare(String(b),'ru'));
  return [...new Set(getFiltered().map(r=>r.TU).filter(Boolean))].sort((a,b)=>String(a).localeCompare(String(b),'ru'));
}
function getTuManager(tuVal){
  if(!tuVal||!S.tu)return '';
  const nk=normKey(tuVal);
  const stKey=Object.keys(S.tu).find(st=>normKey(pick(S.tu[st],'ТУ'))===nk);
  if(!stKey)return '';
  const row=S.tu[stKey]||{};
  const fk=Object.keys(row).find(k=>/фио|фи\b|менеджер|территориальн|управляющ/i.test(k));
  return (fk&&row[fk])?String(row[fk]):'';
}
function getPresentationPlanContext(selectedTUs){
  if(typeof planFact!=='function')return {month:'',week:null,mode:'month',rows:[]};
  const months=[...new Set([...Object.keys(S.plan||{}),...(typeof dataMonths==='function'?dataMonths():[])])].sort();
  const modeEl=document.getElementById('pf-mode');
  const mode=modeEl?modeEl.value:(S.pfMode||'month');
  let month='',week=null;
  if(mode==='week'){
    const weeks=typeof wkSort==='function'?wkSort([...S.weeks]):[...S.weeks].sort();
    const wkEl=document.getElementById('pf-week');
    const wk=(wkEl&&wkEl.value)||(S.pfWeek||'');
    week=(wk&&weeks.includes(wk))?wk:(weeks[weeks.length-1]||null);
    month=week?(typeof monthOfWeek==='function'?monthOfWeek(week):''):'';
  }
  if(!month){
    const mEl=document.getElementById('pf-month');
    if(S.planMonth&&months.includes(S.planMonth))month=S.planMonth;
    else if(mEl&&mEl.value&&months.includes(mEl.value))month=mEl.value;
    else if(typeof planDefaultMonth==='function'){
      const def=planDefaultMonth();
      month=(def&&months.includes(def))?def:(months.slice(-1)[0]||'');
    }else{
      month=months.slice(-1)[0]||'';
    }
    week=null;
  }
  const tuSet=new Set((selectedTUs||[]).map(normKey));
  const allRows=month?planFact(month,'','',week):[];
  const rows=tuSet.size?allRows.filter(r=>tuSet.has(normKey(r.tu))):allRows;
  return {month,week,mode:week?'week':'month',rows};
}
function buildStoreTuMap(rows){
  const m={};
  if(S.tu)Object.keys(S.tu).forEach(st=>{const t=pick(S.tu[st],'ТУ');if(t)m[st]=t;});
  (rows||[]).forEach(r=>{if(r.Store&&r.TU&&!m[r.Store])m[r.Store]=r.TU;});
  return m;
}
function buildNativeMatrixSlides(catRows,tab,storeTuMap,C,newSlide,footer,pptx){
  const allDays=[...new Set(catRows.filter(r=>r.Date).map(r=>fD(r.Date)))].sort();
  if(!allDays.length)return false;
  const shownDays=allDays.slice(-14);
  const daySet=new Set(shownDays);
  const fmtD=d=>{const dt=new Date(d);return isNaN(dt)?d:String(dt.getDate()).padStart(2,'0')+'.'+String(dt.getMonth()+1).padStart(2,'0');};
  const isCoffee=tab.id==='coffee';
  const tuMap={};
  catRows.forEach(r=>{
    if(!r.Date||!daySet.has(fD(r.Date)))return;
    const tu=r.TU||storeTuMap[r.Store]||'Без ТУ';
    if(!tuMap[tu])tuMap[tu]={tu,stores:new Set(),days:{},rev:0,loss:0,cups:0};
    const d=fD(r.Date);
    if(!tuMap[tu].days[d])tuMap[tu].days[d]={rev:0,loss:0,cups:0};
    tuMap[tu].stores.add(r.Store);
    tuMap[tu].days[d].rev+=(+r.Revenue||0);
    tuMap[tu].days[d].loss+=(+r.LossRub||0);
    tuMap[tu].days[d].cups+=(+r.SoldKg||0);
    tuMap[tu].rev+=(+r.Revenue||0);
    tuMap[tu].loss+=(+r.LossRub||0);
    tuMap[tu].cups+=(+r.SoldKg||0);
  });
  const tuList=Object.values(tuMap).sort((a,b)=>b.rev-a.rev);
  if(!tuList.length)return false;
  const totDays={};shownDays.forEach(d=>{totDays[d]={rev:0,loss:0,cups:0};});
  const grand={rev:0,loss:0,cups:0,stores:new Set(catRows.map(r=>r.Store)).size};
  tuList.forEach(t=>{
    grand.rev+=t.rev;grand.loss+=t.loss;grand.cups+=t.cups;
    shownDays.forEach(d=>{const v=t.days[d];if(v){totDays[d].rev+=v.rev;totDays[d].loss+=v.loss;totDays[d].cups+=v.cups;}});
  });
  const totCupsDays=new Set(catRows.filter(r=>r.Date&&daySet.has(fD(r.Date))).map(r=>fD(r.Date))).size;
  const buildMetricPages=(title,metric,isMoney)=>{
    const pages=[];const per=14;
    for(let i=0;i<tuList.length;i+=per)pages.push(tuList.slice(i,i+per));
    const tuW=2.15,totW=1.15,extW=0.95;
    const dayW=(12.45-tuW-totW-extW)/Math.max(1,shownDays.length);
    const colW=[tuW,...shownDays.map(()=>dayW),totW,extW];
    const fs=shownDays.length>10?8:9;
    const headOpt={bold:true,color:'FFFFFF',fill:'667EEA',align:'right',valign:'middle'};
    pages.forEach((chunk,pi)=>{
      const sl=newSlide(tab.name+' — '+title+(pages.length>1?' · часть '+(pi+1)+'/'+pages.length:''));
      const note=(allDays.length>shownDays.length?('Показаны последние '+shownDays.length+' дней из '+allDays.length+' · '):'')+
        'В разрезе ТУ: '+tuList.length+' · объектов: '+grand.stores;
      pptxText(sl,note,0.45,0.82,12.45,0.28,{fontSize:10,color:C.muted});
      const hdr=[{text:'ТУ',options:Object.assign({},headOpt,{align:'left'})},...shownDays.map(d=>({text:fmtD(d),options:headOpt})),{text:'Итого',options:headOpt},{text:isCoffee?'Ср.ч.':'% пот.',options:headOpt}];
      const trows=[hdr];
      chunk.forEach(t=>{
        const totV=metric==='revenue'?t.rev:metric==='loss'?t.loss:t.cups;
        const extCell=isCoffee
          ?{text:pptxShortNum(totCupsDays>0?t.cups/totCupsDays:0,false),options:{align:'right',color:C.muted,fill:C.cardBg}}
          :{text:(t.rev>0?(t.loss/t.rev*100).toFixed(1)+'%':'—'),options:{align:'right',bold:true,color:pptxLossColor(t.rev>0?t.loss/t.rev*100:0),fill:C.cardBg}};
        const row=[
          {text:pptxTrim(t.tu,26),options:{bold:true,color:C.textColor,fill:C.cardBg,align:'left'}},
          ...shownDays.map(d=>{const v=t.days[d]?(metric==='revenue'?t.days[d].rev:metric==='loss'?t.days[d].loss:t.days[d].cups):0;return {text:pptxShortNum(v,isMoney),options:{align:'right',color:v>0?C.textColor:C.muted,fill:C.cardBg}};}),
          {text:pptxShortNum(totV,isMoney),options:{align:'right',bold:true,color:C.textColor,fill:C.cardBg}},
          extCell
        ];
        trows.push(row);
      });
      if(pi===pages.length-1){
        const gTot=metric==='revenue'?grand.rev:metric==='loss'?grand.loss:grand.cups;
        const gPct=grand.rev>0?grand.loss/grand.rev*100:0;
        const gExt=isCoffee
          ?{text:pptxShortNum((grand.stores>0&&totCupsDays>0)?grand.cups/grand.stores/totCupsDays:0,false),options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}}
          :{text:gPct.toFixed(1)+'%',options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}};
        trows.push([
          {text:'ИТОГО',options:{bold:true,color:'FFFFFF',fill:'4F46E5',align:'left'}},
          ...shownDays.map(d=>{const v=metric==='revenue'?totDays[d].rev:metric==='loss'?totDays[d].loss:totDays[d].cups;return {text:pptxShortNum(v,isMoney),options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}};}),
          {text:pptxShortNum(gTot,isMoney),options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}},
          gExt
        ]);
      }
      const rowH=pages.length===1?Math.min(0.36,Math.max(0.28,5.6/(chunk.length+2))):0.32;
      sl.addTable(trows,{x:0.45,y:1.18,w:12.45,colW,fontSize:fs,fontFace:'Segoe UI',color:C.textColor,border:{type:'solid',color:C.cardLine,pt:0.5},rowH,valign:'middle'});
      footer(sl);
    });
  };
  if(isCoffee){
    buildMetricPages('чашки по ТУ и дням','cups',false);
  }else{
    buildMetricPages('выручка по ТУ и дням','revenue',true);
    buildMetricPages('потери по ТУ и дням','loss',true);
  }
  return true;
}
function buildNativeWeekCompSlides(tab,w1,w2,storeTuMap,C,newSlide,footer,pptx){
  const base=typeof getFilteredForComparison==='function'?getFilteredForComparison(tab.cat):getFiltered(tab.cat);
  const cdOk=r=>{if(!S.compDays)return true;if(!r.Date)return false;return !!S.compDays[(new Date(r.Date).getDay()+6)%7];};
  const rows1=base.filter(r=>String(r.Week)===String(w1)&&cdOk(r));
  const rows2=base.filter(r=>String(r.Week)===String(w2)&&cdOk(r));
  const allRows=[...rows1,...rows2];
  if(!allRows.length)return false;
  const daySuf=typeof compDaysSuffix==='function'?compDaysSuffix():'';
  const metrics=tab.id==='coffee'
    ?[{metric:'cups',title:'сравнение по чашкам (ТУ)',isMoney:false,isLoss:false}]
    :tab.id==='bakery'
      ?[{metric:'revenue',title:'сравнение выручки по неделям (ТУ)',isMoney:true,isLoss:false},{metric:'loss',title:'сравнение потерь по неделям (ТУ)',isMoney:true,isLoss:true},{metric:'qty',title:'сравнение по штукам (ТУ)',isMoney:false,isLoss:false}]
      :[{metric:'revenue',title:'сравнение выручки по неделям (ТУ)',isMoney:true,isLoss:false},{metric:'loss',title:'сравнение потерь по неделям (ТУ)',isMoney:true,isLoss:true}];
  const getV=(r,m)=>m==='revenue'?(+r.Revenue||0):m==='loss'?(+r.LossRub||0):(+r.SoldKg||0);
  const fmtV=(v,money)=>money?pptxShortNum(v,true):Math.round(v||0).toLocaleString('ru-RU');
  const headOpt={bold:true,color:'FFFFFF',fill:'667EEA',valign:'middle'};
  metrics.forEach(m=>{
    const tuMap={};
    const stMap={};
    const accum=(arr,slot)=>arr.forEach(r=>{
      const tu=r.TU||storeTuMap[r.Store]||'Без ТУ';
      const v=getV(r,m.metric);
      if(!tuMap[tu])tuMap[tu]={tu,stores:new Set(),v1:0,v2:0};
      tuMap[tu].stores.add(r.Store);tuMap[tu][slot]+=v;
      if(!stMap[r.Store])stMap[r.Store]={store:r.Store,tu,v1:0,v2:0};
      stMap[r.Store][slot]+=v;
    });
    accum(rows1,'v1');accum(rows2,'v2');
    const tuList=Object.values(tuMap).sort((a,b)=>b.v2-a.v2);
    const stList=Object.values(stMap);
    const tot1=tuList.reduce((s,t)=>s+t.v1,0),tot2=tuList.reduce((s,t)=>s+t.v2,0);
    const totDiff=tot2-tot1,totPct=tot1>0?(totDiff/tot1*100):(tot2>0?100:0);
    const per=12;const pages=[];for(let i=0;i<tuList.length;i+=per)pages.push(tuList.slice(i,i+per));
    pages.forEach((chunk,pi)=>{
      const sl=newSlide(tab.name+' — '+m.title+(pages.length>1?' · часть '+(pi+1)+'/'+pages.length:''));
      pptxText(sl,'Неделя '+w1+' → Неделя '+w2+daySuf+' · объектов: '+stList.length+' · ТУ: '+tuList.length,0.45,0.82,12.45,0.28,{fontSize:10,color:C.muted});
      const trows=[[
        {text:'ТУ',options:Object.assign({},headOpt,{align:'left'})},
        {text:'Об.',options:Object.assign({},headOpt,{align:'right'})},
        {text:'Нед. '+w1,options:Object.assign({},headOpt,{align:'right'})},
        {text:'Нед. '+w2,options:Object.assign({},headOpt,{align:'right'})},
        {text:'Δ',options:Object.assign({},headOpt,{align:'right'})},
        {text:'Δ %',options:Object.assign({},headOpt,{align:'right'})}
      ]];
      chunk.forEach(t=>{
        const df=t.v2-t.v1,pc=t.v1>0?(df/t.v1*100):(t.v2>0?100:0);
        trows.push([
          {text:pptxTrim(t.tu,32),options:{bold:true,color:C.textColor,fill:C.cardBg}},
          {text:String(t.stores.size),options:{align:'right',color:C.muted,fill:C.cardBg}},
          {text:fmtV(t.v1,m.isMoney),options:{align:'right',color:C.textColor,fill:C.cardBg}},
          {text:fmtV(t.v2,m.isMoney),options:{align:'right',bold:true,color:C.textColor,fill:C.cardBg}},
          {text:(df>=0?'+':'−')+fmtV(Math.abs(df),m.isMoney),options:{align:'right',color:(m.isLoss?df<=0:df>=0)?'10B981':'EF4444',fill:C.cardBg}},
          Object.assign({options:Object.assign({align:'right',fill:C.cardBg},pptxPctDelta(pc,m.isLoss).options)},pptxPctDelta(pc,m.isLoss))
        ]);
      });
      if(pi===pages.length-1){
        const tdf=tot2-tot1;
        trows.push([
          {text:'ИТОГО',options:{bold:true,color:'FFFFFF',fill:'4F46E5'}},
          {text:String(stList.length),options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}},
          {text:fmtV(tot1,m.isMoney),options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}},
          {text:fmtV(tot2,m.isMoney),options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}},
          {text:(tdf>=0?'+':'−')+fmtV(Math.abs(tdf),m.isMoney),options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}},
          {text:(totPct>=0?'▲ +':'▼ −')+Math.abs(totPct).toFixed(1)+'%',options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}}
        ]);
      }
      sl.addTable(trows,{x:0.45,y:1.2,w:12.45,colW:[3.15,0.8,2.05,2.05,2.2,2.2],fontSize:10,fontFace:'Segoe UI',color:C.textColor,border:{type:'solid',color:C.cardLine,pt:0.5},rowH:0.36,valign:'middle'});
      footer(sl);
    });
    if(stList.length>12){
      const scored=stList.map(s=>{const df=s.v2-s.v1,pc=s.v1>0?(df/s.v1*100):(s.v2>0?100:0);return {store:s.store,tu:s.tu,v1:s.v1,v2:s.v2,df,pc};});
      const goodSorted=scored.slice().sort((a,b)=>m.isLoss?(a.pc-b.pc):(b.pc-a.pc)).slice(0,9);
      const badSorted=scored.slice().sort((a,b)=>m.isLoss?(b.pc-a.pc):(a.pc-b.pc)).slice(0,9);
      const sl2=newSlide(tab.name+' — '+m.title+': лидеры и зона внимания');
      pptxText(sl2,'Неделя '+w1+' → Неделя '+w2+daySuf+' · показаны топ-9 объектов с каждой стороны из '+stList.length,0.45,0.82,12.45,0.28,{fontSize:10,color:C.muted});
      const colTbl=(x0,titleTxt,accent,arr)=>{
        sl2.addShape(pptx.ShapeType.roundRect,{x:x0,y:1.18,w:6.05,h:5.75,fill:{color:C.cardBg},line:{color:C.cardLine},rectRadius:0.06});
        pptxText(sl2,titleTxt,x0+0.18,1.30,5.7,0.32,{fontSize:12,bold:true,color:accent});
        const rowsC=[[
          {text:'Объект',options:{bold:true,color:'FFFFFF',fill:accent,fontSize:8.5}},
          {text:'Нед.1→2',options:{bold:true,color:'FFFFFF',fill:accent,align:'right',fontSize:8.5}},
          {text:'Δ%',options:{bold:true,color:'FFFFFF',fill:accent,align:'right',fontSize:8.5}}
        ]];
        arr.forEach(s=>{
          rowsC.push([
            {text:pptxTrim(s.store,22)+(s.tu?(' · '+pptxTrim(s.tu,10)):''),options:{color:C.textColor,fill:C.cardBg,fontSize:8.5}},
            {text:fmtV(s.v1,m.isMoney)+' → '+fmtV(s.v2,m.isMoney),options:{align:'right',color:C.muted,fill:C.cardBg,fontSize:8}},
            Object.assign({options:Object.assign({align:'right',fill:C.cardBg,fontSize:8.5},pptxPctDelta(s.pc,m.isLoss).options)},pptxPctDelta(s.pc,m.isLoss))
          ]);
        });
        sl2.addTable(rowsC,{x:x0+0.15,y:1.68,w:5.75,colW:[2.65,2.1,1.0],fontSize:8.5,fontFace:'Segoe UI',color:C.textColor,border:{type:'solid',color:C.cardLine,pt:0.4},rowH:0.46,valign:'middle'});
      };
      colTbl(0.45,m.isLoss?'🏆 Лучшая динамика потерь':'🏆 Топ роста', '10B981', goodSorted);
      colTbl(6.80,m.isLoss?'⚠️ Наибольший рост потерь':'⚠️ Наибольшее падение', 'EF4444', badSorted);
      footer(sl2);
    }
  });
  return true;
}
async function buildPresentation(){
  _filterCache.clear();
  if(typeof PptxGenJS==='undefined')throw new Error('Библиотека PowerPoint не загружена.');
  if(!S.sales.length)throw new Error('Нет данных по текущим фильтрам.');
  const pptx=new PptxGenJS();
  pptx.layout='LAYOUT_WIDE';
  pptx.author='Аналитический Дашборд';pptx.company='Аналитический Дашборд';pptx.subject='Аналитический отчёт';pptx.title='Аналитический отчёт';pptx.lang='ru-RU';
  const filters=getPresentationFilters();
  const period=getPeriodText();
  const today=new Date().toLocaleDateString('ru-RU');
  const dark=document.body.classList.contains('dark');
  const C={bg:dark?'0B1220':'F5F7FA',textColor:dark?'F9FAFB':'1F2937',muted:dark?'9CA3AF':'6B7280',cardBg:dark?'111827':'FFFFFF',cardLine:dark?'374151':'E5E7EB'};
  const rows=getFiltered();
  const rev=rows.reduce((a,x)=>a+(x.Revenue||0),0);
  const loss=rows.reduce((a,x)=>a+(x.LossRub||0),0);
  const pct=rev?loss/rev*100:0;
  const stores=new Set(rows.map(x=>x.Store)).size;
  const catRev={};rows.forEach(x=>{catRev[x.Category]=(catRev[x.Category]||0)+(x.Revenue||0);});
  const catSorted=Object.entries(catRev).sort((a,b)=>b[1]-a[1]);
  const selectedTUList=getPresentationSelectedTUs();
  const isMultiTU=selectedTUList.length>1;
  const tuName=selectedTUList.length===1?selectedTUList[0]:'';
  const storeTuMap=buildStoreTuMap(rows);
  const filtersShort=selectedTUList.length>3
    ? filters.replace('ТУ: '+[...SEL.tu].join(', '),'ТУ: '+selectedTUList.length+' тер.')
    : filters;
  let num=0;
  const header=(slide,title)=>{slide.background={color:C.bg};slide.addShape(pptx.ShapeType.rect,{x:0,y:0,w:13.333,h:0.72,fill:{color:C.cardBg},line:{color:C.cardBg}});slide.addShape(pptx.ShapeType.rect,{x:0,y:0.70,w:13.333,h:0.03,fill:{color:'667EEA'},line:{color:'667EEA'}});pptxText(slide,pptxTrim(title,76),0.45,0.17,9.2,0.35,{fontSize:16,bold:true,color:C.textColor});pptxText(slide,pptxTrim(filtersShort,62),9.7,0.22,3.2,0.3,{fontSize:8,color:C.muted,align:'right'});};
  const footer=(slide)=>{pptxText(slide,`Аналитический Дашборд v3.24.47 · ${period}`,0.45,7.18,10.5,0.2,{fontSize:8,color:C.muted});pptxText(slide,String(num),12.45,7.18,0.4,0.2,{fontSize:8,color:C.muted,align:'right'});};
  const newSlide=(title)=>{num++;const s=pptx.addSlide();header(s,title);return s;};
  const kpiCards=(slide,y,items)=>{items.forEach((k,i)=>{const x=0.6+i*3.1;slide.addShape(pptx.ShapeType.rect,{x,y,w:2.85,h:1.5,fill:{color:C.cardBg},line:{color:C.cardLine}});slide.addShape(pptx.ShapeType.rect,{x,y,w:0.07,h:1.5,fill:{color:k[2]||'667EEA'},line:{color:k[2]||'667EEA'}});pptxText(slide,k[0],x+0.22,y+0.18,2.5,0.3,{fontSize:11,color:C.muted});pptxText(slide,k[1],x+0.22,y+0.55,2.5,0.7,{fontSize:21,bold:true,color:C.textColor});});};
  /* 1. Титул */
  let s=pptx.addSlide();s.background={color:C.bg};
  s.addShape(pptx.ShapeType.rect,{x:0.6,y:0.8,w:12.13,h:3.1,fill:{color:'667EEA'},line:{color:'667EEA'}});
  s.addShape(pptx.ShapeType.rect,{x:0.6,y:0.8,w:12.13,h:0.12,fill:{color:'A5B4FC'},line:{color:'A5B4FC'}});
  pptxText(s,isMultiTU?'СВОДНЫЙ АНАЛИТИЧЕСКИЙ ОТЧЁТ':'АНАЛИТИЧЕСКИЙ ОТЧЁТ',0.95,1.1,11.4,0.35,{fontSize:13,bold:true,color:'E0E7FF',charSpacing:3});
  pptxText(s,'Продажи · потери · ассортимент',0.95,1.55,11.4,0.8,{fontSize:33,bold:true,color:'FFFFFF'});
  const titleTerritory=selectedTUList.length===1
    ? ('Территория: '+selectedTUList[0]+' · ')
    : (selectedTUList.length<=3
      ? ('Территории ('+selectedTUList.length+' ТУ): '+selectedTUList.join(', ')+' · ')
      : ('Сводный отчёт · '+selectedTUList.length+' ТУ ('+stores+' объектов) · '));
  pptxText(s,pptxTrim(titleTerritory+period,115),0.95,2.5,11.4,0.4,{fontSize:15,color:'E0E7FF'});
  pptxText(s,'Фильтры: '+pptxTrim(filters,145),0.95,2.95,11.4,0.6,{fontSize:11,color:'C7D2FE'});
  kpiCards(s,4.3,[['Выручка',pptxNum(rev)+' ₽','667EEA'],['Потери',pptxNum(loss)+' ₽','EF4444'],['% потерь',pct.toFixed(1)+'%','F59E0B'],['Объектов',String(stores),'10B981']]);
  pptxText(s,'Сформировано '+today+' · Аналитический Дашборд v3.24.47',0.6,6.2,12.1,0.3,{fontSize:10,color:C.muted});
  /* 2. Краткие итоги */
  s=newSlide('Краткие итоги');
  kpiCards(s,0.95,[['Выручка',pptxNum(rev)+' ₽','667EEA'],['Потери',pptxNum(loss)+' ₽','EF4444'],['% потерь',pct.toFixed(1)+'%','F59E0B'],['Объектов',String(stores),'10B981']]);
  if(catSorted.length){
    pptxText(s,'Структура выручки по категориям',0.6,2.75,12.1,0.35,{fontSize:14,bold:true,color:C.textColor});
    const head={bold:true,color:'FFFFFF',fill:'667EEA'};
    const trows=[[{text:'Категория',options:head},{text:'Выручка, ₽',options:Object.assign({align:'right'},head)},{text:'Потери, ₽',options:Object.assign({align:'right'},head)},{text:'% потерь',options:Object.assign({align:'right'},head)},{text:'Доля',options:Object.assign({align:'right'},head)}]];
    const catLoss={};rows.forEach(x=>{catLoss[x.Category]=(catLoss[x.Category]||0)+(x.LossRub||0);});
    catSorted.slice(0,11).forEach(([cat,val])=>{
      const cl=catLoss[cat]||0,cp=val>0?cl/val*100:0;
      const cell={color:C.textColor,fill:C.cardBg};
      trows.push([
        {text:cat,options:cell},
        {text:pptxNum(val),options:Object.assign({align:'right'},cell)},
        {text:pptxNum(cl),options:Object.assign({align:'right',color:'EF4444'},cell)},
        {text:cp.toFixed(1)+'%',options:{align:'right',bold:true,color:pptxLossColor(cp),fill:C.cardBg}},
        {text:(rev?val/rev*100:0).toFixed(1)+'%',options:Object.assign({align:'right'},cell)}
      ]);
    });
    s.addTable(trows,{x:0.6,y:3.2,w:12.13,colW:[4.13,2.4,2.2,1.6,1.8],fontSize:11,fontFace:'Segoe UI',color:C.textColor,border:{type:'solid',color:C.cardLine,pt:0.5},rowH:0.32,valign:'middle'});
  }
  footer(s);
  /* 3. Содержание */
  const allTabs=[{id:'main',name:'Главная',cat:null},{id:'network',name:'Сеть (УСК)',cat:null},{id:'ge',name:'ГЕ',cat:'ГЕ'},{id:'kok',name:'КОК',cat:'КОК'},{id:'coffee',name:'Кофе',cat:'Кофе'},{id:'bakery',name:'Пекарня',cat:'Пекарня'},{id:'cluster',name:'Кластеризация',cat:null}];
  const included=allTabs.filter(t=>!(t.id==='network'&&!isMultiTU)&&!(t.cat&&getFiltered(t.cat).length===0));
  /* v3.24.47: план-факт за выбранный на вкладке «План-факт» месяц (или неделю) для выбранных ТУ */
  const pfCtx=getPresentationPlanContext(selectedTUList);
  const pfMonth=pfCtx.month,pfWeek=pfCtx.week,pfMode=pfCtx.mode,pfRows=pfCtx.rows;
  const tocList=[];included.forEach(t=>{if(t.id==='cluster'&&pfRows.length)tocList.push({name:'План-факт'});tocList.push(t);});
  s=newSlide('📋 Содержание отчёта');
  const tocIcon={main:'🏠',network:'🌐',ge:'🍱',kok:'🍕',coffee:'☕',bakery:'🥐',cluster:'🧩'};
  const tocDesc={main:'выручка, потери, динамика по дням и топы',network:'сравнение выбранных ТУ, динамика и лучшие/проблемные объекты',ge:'готовая еда: динамика, топы, объекты',kok:'кулинария: динамика, топы, объекты',coffee:'кофе: чашки, динамика, топы',bakery:'пекарня: динамика, топы, сравнение по штукам',cluster:'ассортиментные кластеры по объектам'};
  const tocCol=['667EEA','10B981','F59E0B','EF4444','8B5CF6','0EA5E9','EC4899','14B8A6'];
  const tocStep=tocList.length>7?Math.min(0.68,5.9/tocList.length):0.74;
  tocList.forEach((t,i)=>{const y=1.02+i*tocStep;const col=tocCol[i%tocCol.length];const icon=t.id?(tocIcon[t.id]||'📄'):(t.name==='План-факт'?'🎯':'');const desc=t.id?(tocDesc[t.id]||''):(t.name==='План-факт'?('план, факт, прогноз и норма списаний'+(pfMonth?(' · '+monthLabel(pfMonth)):'')):'');
    s.addShape(pptx.ShapeType.ellipse,{x:0.7,y:y+0.05,w:0.44,h:0.44,fill:{color:col},line:{color:col}});
    pptxText(s,String(i+1),0.7,y+0.11,0.44,0.3,{fontSize:14,bold:true,color:'FFFFFF',align:'center'});
    pptxText(s,icon+'  '+t.name,1.35,y,11.0,0.36,{fontSize:16,bold:true,color:C.textColor});
    if(desc)pptxText(s,desc,1.62,y+0.36,10.7,0.26,{fontSize:10,color:C.muted});
    s.addShape(pptx.ShapeType.rect,{x:1.35,y:y+tocStep-0.08,w:11.3,h:0.012,fill:{color:C.cardLine},line:{color:C.cardLine}});
  });
  footer(s);
  /* слайды по вкладкам */
  const originalTab=document.querySelector('.tab.active')?.dataset.tab||'main';
  const originalClStore=new Set(SEL.clStore),originalClWeeks=new Set(SEL.clWeeks);
  const origNetState={subtab:NETWORK_STATE.subtab,level:NETWORK_STATE.level,selectedTU:NETWORK_STATE.selectedTU,selectedCity:NETWORK_STATE.selectedCity,selectedStore:NETWORK_STATE.selectedStore};
  let prevAnim;
  try{if(typeof Chart!=='undefined'){prevAnim=Chart.defaults.animation;Chart.defaults.animation=false;}}catch(e){}
  const renderObjBarSlide=(title,list,maxVal,metricMode,subLine)=>{
    const sl=newSlide(title);
    pptxText(sl,subLine,0.45,0.82,12.45,0.28,{fontSize:10,color:C.muted});
    pptxText(sl,'Объект'+(isMultiTU?' · ТУ':''),0.95,1.16,3.05,0.25,{fontSize:10,bold:true,color:C.muted});
    pptxText(sl,metricMode==='loss'?'% потерь (длина полосы · зона внимания)':'Выручка (длина полосы) · цвет = % потерь',4.1,1.16,5.0,0.25,{fontSize:10,bold:true,color:C.muted});
    pptxText(sl,'Выручка, ₽',9.2,1.16,1.6,0.25,{fontSize:10,bold:true,color:C.muted,align:'right'});
    pptxText(sl,'Потери, ₽',10.85,1.16,1.3,0.25,{fontSize:10,bold:true,color:C.muted,align:'right'});
    pptxText(sl,'% потерь',12.2,1.16,0.9,0.25,{fontSize:10,bold:true,color:C.muted,align:'right'});
    const y0=1.50,rh=list.length<=10?0.50:0.43;
    list.forEach((o,i)=>{
      const y=y0+i*rh;
      const p=o.rev>0?o.loss/o.rev*100:0;
      const col=pptxLossColor(p);
      sl.addShape(pptx.ShapeType.ellipse,{x:0.45,y:y+0.05,w:0.34,h:0.34,fill:{color:metricMode==='loss'?col:'667EEA'},line:{color:metricMode==='loss'?col:'667EEA'}});
      pptxText(sl,String(o._rank||(i+1)),0.45,y+0.05,0.34,0.34,{fontSize:10,bold:true,color:'FFFFFF',align:'center',valign:'middle'});
      if(isMultiTU&&o.tu){
        pptxText(sl,pptxTrim(o.name,32),0.95,y+0.02,3.05,0.24,{fontSize:10,bold:true,color:C.textColor});
        pptxText(sl,pptxTrim(o.tu,36),0.95,y+0.24,3.05,0.18,{fontSize:8,color:C.muted});
      }else{
        pptxText(sl,pptxTrim(o.name,36),0.95,y,3.05,rh,{fontSize:11,color:C.textColor,valign:'middle'});
      }
      sl.addShape(pptx.ShapeType.roundRect,{x:4.1,y:y+0.09,w:5.0,h:0.24,fill:{color:C.cardBg},line:{color:C.cardLine,width:0.5},rectRadius:0.05});
      const val=metricMode==='loss'?p:o.rev;
      const bw=Math.max(0.06,5.0*Math.min(1,val/Math.max(1,maxVal)));
      sl.addShape(pptx.ShapeType.roundRect,{x:4.1,y:y+0.09,w:bw,h:0.24,fill:{color:col},line:{color:col},rectRadius:0.05});
      pptxText(sl,pptxNum(o.rev),9.2,y,1.6,rh,{fontSize:10.5,bold:true,color:C.textColor,align:'right',valign:'middle'});
      pptxText(sl,pptxNum(o.loss),10.85,y,1.3,rh,{fontSize:10.5,color:'EF4444',align:'right',valign:'middle'});
      pptxText(sl,p.toFixed(1)+'%',12.2,y,0.9,rh,{fontSize:10.5,bold:true,color:col,align:'right',valign:'middle'});
    });
    footer(sl);
  };
  const objectsSlides=(title,a)=>{
    const objs=Object.keys(a.bs||{}).map(st=>({name:st,tu:storeTuMap[st]||'',rev:a.bs[st]||0,loss:(a.bsLoss||{})[st]||0})).sort((x,z)=>z.rev-x.rev);
    if(!objs.length){const sl=newSlide(title);pptxText(sl,'Нет данных по объектам.',0.6,3,12,0.5,{fontSize:16,color:C.muted,align:'center'});footer(sl);return;}
    const totalRev=objs.reduce((s,o)=>s+o.rev,0),totalLoss=objs.reduce((s,o)=>s+o.loss,0);
    const totalSub='Объектов: '+objs.length+'    ·    Выручка: '+pptxNum(totalRev)+' ₽    ·    Потери: '+pptxNum(totalLoss)+' ₽';
    if(isMultiTU&&objs.length>18){
      const topRev=objs.slice(0,12).map((o,i)=>Object.assign({_rank:i+1},o));
      renderObjBarSlide(title+' — топ-12 по выручке',topRev,Math.max(...topRev.map(o=>o.rev),1),'rev','Показано топ-12 из '+objs.length+' объектов    ·    '+totalSub);
      const worst=objs.filter(o=>o.rev>0).map(o=>Object.assign({},o,{lp:o.loss/o.rev*100})).sort((a,b)=>b.lp-a.lp).slice(0,12).map((o,i)=>Object.assign({_rank:i+1},o));
      if(worst.length){
        renderObjBarSlide(title+' — топ-12 по % потерь (зона внимания)',worst,Math.max(...worst.map(o=>o.lp),1),'loss','Наихудшие по доле потерь среди '+objs.length+' объектов    ·    '+totalSub);
      }
      return;
    }
    const maxRev=Math.max(...objs.map(o=>o.rev),1);
    const per=(isMultiTU&&objs.length>12)?10:12,chunks=[];for(let i=0;i<objs.length;i+=per)chunks.push(objs.slice(i,i+per));
    chunks.forEach((chunk,ci)=>{
      renderObjBarSlide(title+(chunks.length>1?' · часть '+(ci+1)+'/'+chunks.length:''),chunk.map((o,i)=>Object.assign({_rank:ci*per+i+1},o)),maxRev,'rev',totalSub);
    });
  };
  const addNetworkSlides=async(panel)=>{
    const tuMap={};
    rows.forEach(r=>{
      const tu=r.TU||storeTuMap[r.Store]||'Без ТУ';
      if(!tuMap[tu])tuMap[tu]={tu,stores:new Set(),cities:new Set(),rev:0,loss:0,w1Rev:0,w2Rev:0,w1Loss:0,w2Loss:0};
      tuMap[tu].stores.add(r.Store);
      if(r.City)tuMap[tu].cities.add(r.City);
      tuMap[tu].rev+=(+r.Revenue||0);
      tuMap[tu].loss+=(+r.LossRub||0);
    });
    const w1=document.getElementById('c-w1')?document.getElementById('c-w1').value:'';
    const w2=document.getElementById('c-w2')?document.getElementById('c-w2').value:'';
    const hasComp=!!(w1&&w2);
    if(hasComp){
      const cbase=typeof getNetworkCompData==='function'?getNetworkCompData():rows;
      const cdOk=r=>{if(!S.compDays)return true;if(!r.Date)return false;return !!S.compDays[(new Date(r.Date).getDay()+6)%7];};
      cbase.forEach(r=>{
        if(!cdOk(r))return;
        const tu=r.TU||storeTuMap[r.Store]||'Без ТУ';
        if(!tuMap[tu])return;
        if(String(r.Week)===String(w1)){tuMap[tu].w1Rev+=(+r.Revenue||0);tuMap[tu].w1Loss+=(+r.LossRub||0);}
        else if(String(r.Week)===String(w2)){tuMap[tu].w2Rev+=(+r.Revenue||0);tuMap[tu].w2Loss+=(+r.LossRub||0);}
      });
    }
    const tuRows=Object.values(tuMap).map(t=>{
      const lp=t.rev>0?t.loss/t.rev*100:0;
      const share=rev>0?t.rev/rev*100:0;
      const revDelta=t.w1Rev>0?((t.w2Rev-t.w1Rev)/t.w1Rev*100):(t.w2Rev>0?100:0);
      const lossDelta=t.w1Loss>0?((t.w2Loss-t.w1Loss)/t.w1Loss*100):(t.w2Loss>0?100:0);
      return {tu:t.tu,stores:t.stores.size,cities:t.cities.size,rev:t.rev,loss:t.loss,lp,share,w1Rev:t.w1Rev,w2Rev:t.w2Rev,w1Loss:t.w1Loss,w2Loss:t.w2Loss,revDelta,lossDelta};
    }).sort((a,b)=>b.rev-a.rev);
    if(!tuRows.length)return;
    const headOpt={bold:true,color:'FFFFFF',fill:'667EEA',valign:'middle'};
    const tuPages=[];for(let i=0;i<tuRows.length;i+=14)tuPages.push(tuRows.slice(i,i+14));
    tuPages.forEach((chunk,pi)=>{
      const sl=newSlide('Сеть — сводные показатели по ТУ'+(tuPages.length>1?' · часть '+(pi+1)+'/'+tuPages.length:''));
      const tblY=pi===0?2.46:1.05;
      if(pi===0){
        kpiCards(sl,0.90,[['Выручка',pptxNum(rev)+' ₽','667EEA'],['Потери',pptxNum(loss)+' ₽','EF4444'],['% потерь',pct.toFixed(2)+'%','F59E0B'],['ТУ / Объектов',tuRows.length+' / '+stores,'10B981']]);
      }
      const hdr=hasComp?[
        {text:'ТУ',options:Object.assign({},headOpt,{align:'left'})},
        {text:'Об.',options:Object.assign({},headOpt,{align:'right'})},
        {text:'Выручка',options:Object.assign({},headOpt,{align:'right'})},
        {text:'Потери',options:Object.assign({},headOpt,{align:'right'})},
        {text:'% потерь',options:Object.assign({},headOpt,{align:'right'})},
        {text:'Δ Выр. ('+w1+'→'+w2+')',options:Object.assign({},headOpt,{align:'right'})},
        {text:'Δ Пот. ('+w1+'→'+w2+')',options:Object.assign({},headOpt,{align:'right'})},
        {text:'Доля',options:Object.assign({},headOpt,{align:'right'})}
      ]:[
        {text:'ТУ',options:Object.assign({},headOpt,{align:'left'})},
        {text:'Объектов',options:Object.assign({},headOpt,{align:'right'})},
        {text:'Городов',options:Object.assign({},headOpt,{align:'right'})},
        {text:'Выручка',options:Object.assign({},headOpt,{align:'right'})},
        {text:'Доля',options:Object.assign({},headOpt,{align:'right'})},
        {text:'Потери',options:Object.assign({},headOpt,{align:'right'})},
        {text:'% потерь',options:Object.assign({},headOpt,{align:'right'})}
      ];
      const trows=[hdr];
      chunk.forEach(t=>{
        const cell={color:C.textColor,fill:C.cardBg};
        if(hasComp){
          const rd=pptxPctDelta(t.revDelta,false),ld=pptxPctDelta(t.lossDelta,true);
          trows.push([
            {text:pptxTrim(t.tu,28),options:Object.assign({bold:true},cell)},
            {text:String(t.stores),options:Object.assign({align:'right'},cell)},
            {text:pptxNum(t.rev)+' ₽',options:Object.assign({align:'right'},cell)},
            {text:pptxNum(t.loss)+' ₽',options:Object.assign({align:'right',color:'EF4444'},cell)},
            {text:t.lp.toFixed(2)+'%',options:{align:'right',bold:true,color:pptxLossColor(t.lp),fill:C.cardBg}},
            rd,
            ld,
            {text:t.share.toFixed(1)+'%',options:Object.assign({align:'right',color:C.muted},cell)}
          ]);
        }else{
          trows.push([
            {text:pptxTrim(t.tu,32),options:Object.assign({bold:true},cell)},
            {text:String(t.stores),options:Object.assign({align:'right'},cell)},
            {text:String(t.cities),options:Object.assign({align:'right'},cell)},
            {text:pptxNum(t.rev)+' ₽',options:Object.assign({align:'right'},cell)},
            {text:t.share.toFixed(1)+'%',options:Object.assign({align:'right',color:C.muted},cell)},
            {text:pptxNum(t.loss)+' ₽',options:Object.assign({align:'right',color:'EF4444'},cell)},
            {text:t.lp.toFixed(2)+'%',options:{align:'right',bold:true,color:pptxLossColor(t.lp),fill:C.cardBg}}
          ]);
        }
      });
      if(pi===tuPages.length-1){
        trows.push(hasComp?[
          {text:'ИТОГО',options:{bold:true,color:'FFFFFF',fill:'4F46E5'}},
          {text:String(stores),options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}},
          {text:pptxNum(rev)+' ₽',options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}},
          {text:pptxNum(loss)+' ₽',options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}},
          {text:pct.toFixed(2)+'%',options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}},
          {text:'—',options:{align:'right',color:'FFFFFF',fill:'4F46E5'}},
          {text:'—',options:{align:'right',color:'FFFFFF',fill:'4F46E5'}},
          {text:'100%',options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}}
        ]:[
          {text:'ИТОГО',options:{bold:true,color:'FFFFFF',fill:'4F46E5'}},
          {text:String(stores),options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}},
          {text:String(new Set(rows.map(r=>r.City).filter(Boolean)).size),options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}},
          {text:pptxNum(rev)+' ₽',options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}},
          {text:'100%',options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}},
          {text:pptxNum(loss)+' ₽',options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}},
          {text:pct.toFixed(2)+'%',options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}}
        ]);
      }
      const colW=hasComp?[2.35,0.70,1.85,1.55,1.05,1.75,1.75,1.45]:[3.10,1.15,1.15,2.25,1.10,2.10,1.60];
      const netRowH=trows.length>=15?0.30:(trows.length>=13?0.31:(pi===0?0.33:0.35));
      sl.addTable(trows,{x:0.45,y:tblY,w:12.45,colW,fontSize:trows.length>=13?9:9.5,fontFace:'Segoe UI',color:C.textColor,border:{type:'solid',color:C.cardLine,pt:0.5},rowH:netRowH,valign:'middle'});
      footer(sl);
    });
    const netCv=panel?panel.querySelector('#network-weeks'):null;
    const netCard=netCv?netCv.closest('.chart-card'):null;
    if(netCard){
      try{
        await waitForChartsReady(netCard,3000);
        const cv=await captureBlockClean(netCard);
        const slDyn=newSlide('Сеть — динамика выручки и потерь по неделям');
        placeImg(slDyn,cv,{x:0,y:0,w:cv.width,h:cv.height},{x:0.5,y:0.95,w:12.33,h:5.95});
        footer(slDyn);
      }catch(e){}
    }
    const perBar=10,barPages=[];for(let i=0;i<tuRows.length;i+=perBar)barPages.push(tuRows.slice(i,i+perBar));
    const maxTuRev=Math.max(...tuRows.map(t=>t.rev),1);
    barPages.forEach((chunk,pi)=>{
      const sl=newSlide('Сеть — рейтинг ТУ по выручке и % потерь'+(barPages.length>1?' · часть '+(pi+1)+'/'+barPages.length:''));
      pptxText(sl,'ТУ: '+tuRows.length+' · Объектов: '+stores+' · Выручка: '+pptxNum(rev)+' ₽ · Потери: '+pptxNum(loss)+' ₽ ('+pct.toFixed(2)+'%)',0.45,0.82,12.45,0.28,{fontSize:10,color:C.muted});
      pptxText(sl,'Территория',0.95,1.16,2.8,0.25,{fontSize:10,bold:true,color:C.muted});
      pptxText(sl,'Выручка (длина полосы) · цвет = % потерь',3.95,1.16,4.65,0.25,{fontSize:10,bold:true,color:C.muted});
      pptxText(sl,'Выручка, ₽',8.70,1.16,1.75,0.25,{fontSize:10,bold:true,color:C.muted,align:'right'});
      pptxText(sl,'Потери, ₽',10.50,1.16,1.45,0.25,{fontSize:10,bold:true,color:C.muted,align:'right'});
      pptxText(sl,'% потерь',12.00,1.16,0.95,0.25,{fontSize:10,bold:true,color:C.muted,align:'right'});
      const y0=1.52,rh=0.52;
      chunk.forEach((t,i)=>{
        const y=y0+i*rh;
        const col=pptxLossColor(t.lp);
        sl.addShape(pptx.ShapeType.ellipse,{x:0.45,y:y+0.06,w:0.34,h:0.34,fill:{color:'667EEA'},line:{color:'667EEA'}});
        pptxText(sl,String(pi*perBar+i+1),0.45,y+0.06,0.34,0.34,{fontSize:10,bold:true,color:'FFFFFF',align:'center',valign:'middle'});
        pptxText(sl,pptxTrim(t.tu,30),0.95,y+0.02,2.85,0.26,{fontSize:10.5,bold:true,color:C.textColor});
        pptxText(sl,t.stores+' об. · '+t.cities+' гор.',0.95,y+0.26,2.85,0.18,{fontSize:8,color:C.muted});
        sl.addShape(pptx.ShapeType.roundRect,{x:3.95,y:y+0.10,w:4.65,h:0.26,fill:{color:C.cardBg},line:{color:C.cardLine,width:0.5},rectRadius:0.05});
        const bw=Math.max(0.06,4.65*t.rev/maxTuRev);
        sl.addShape(pptx.ShapeType.roundRect,{x:3.95,y:y+0.10,w:bw,h:0.26,fill:{color:col},line:{color:col},rectRadius:0.05});
        pptxText(sl,pptxNum(t.rev),8.70,y,1.75,rh,{fontSize:10.5,bold:true,color:C.textColor,align:'right',valign:'middle'});
        pptxText(sl,pptxNum(t.loss),10.50,y,1.45,rh,{fontSize:10.5,color:'EF4444',align:'right',valign:'middle'});
        pptxText(sl,t.lp.toFixed(1)+'%',12.00,y,0.95,rh,{fontSize:10.5,bold:true,color:col,align:'right',valign:'middle'});
      });
      footer(sl);
    });
    const stList=Object.values(aggByStore(rows)).filter(st=>st.rev>0);
    if(stList.length>4){
      const best=stList.slice().sort((a,b)=>a.lp-b.lp).slice(0,10);
      const worst=stList.slice().sort((a,b)=>b.lp-a.lp).slice(0,10);
      const slTop=newSlide('Сеть — лучшие и проблемные объекты по % потерь');
      pptxText(slTop,'Показаны топ-10 лучших и топ-10 проблемных объектов из '+stList.length+' (с выручкой > 0)',0.45,0.80,12.45,0.26,{fontSize:10,color:C.muted});
      const drawTopCard=(x0,titleTxt,accent,arr)=>{
        slTop.addShape(pptx.ShapeType.roundRect,{x:x0,y:1.14,w:6.05,h:5.82,fill:{color:C.cardBg},line:{color:C.cardLine},rectRadius:0.06});
        pptxText(slTop,titleTxt,x0+0.18,1.24,5.7,0.32,{fontSize:12,bold:true,color:accent});
        const hOpt={bold:true,color:'FFFFFF',fill:accent,fontSize:8.5,valign:'middle'};
        const tr=[[
          {text:'Объект · ТУ',options:Object.assign({},hOpt,{align:'left'})},
          {text:'Выручка',options:Object.assign({},hOpt,{align:'right'})},
          {text:'Потери',options:Object.assign({},hOpt,{align:'right'})},
          {text:'%',options:Object.assign({},hOpt,{align:'right'})}
        ]];
        arr.forEach(st=>{
          const tu=st.tu||storeTuMap[st.store]||'';
          tr.push([
            {text:pptxTrim(st.store,22)+(tu?(' · '+pptxTrim(tu,10)):''),options:{color:C.textColor,fill:C.cardBg,fontSize:8.5}},
            {text:pptxShortNum(st.rev,true),options:{align:'right',color:C.textColor,fill:C.cardBg,fontSize:8.5}},
            {text:pptxShortNum(st.loss,true),options:{align:'right',color:'EF4444',fill:C.cardBg,fontSize:8.5}},
            {text:st.lp.toFixed(1)+'%',options:{align:'right',bold:true,color:pptxLossColor(st.lp),fill:C.cardBg,fontSize:8.5}}
          ]);
        });
        slTop.addTable(tr,{x:x0+0.15,y:1.62,w:5.75,colW:[2.85,1.15,1.0,0.75],fontSize:8.5,fontFace:'Segoe UI',color:C.textColor,border:{type:'solid',color:C.cardLine,pt:0.4},rowH:0.44,valign:'middle'});
      };
      drawTopCard(0.45,'🏆 Топ-10 лучших по % потерь','10B981',best);
      drawTopCard(6.80,'⚠️ Топ-10 проблемных по % потерь','EF4444',worst);
      footer(slTop);
    }
  };
  const buildPfTotals=(list)=>{
    const t=list.reduce((a,r)=>{const x=r.total||{};a.pr+=x.planRev||0;a.fr+=x.factRev||0;a.al+=x.allow||0;a.fl+=x.factLoss||0;a.pjr+=x.projRev||0;a.pjl+=x.projLoss||0;return a;},{pr:0,fr:0,al:0,fl:0,pjr:0,pjl:0});
    t.ach=t.pr>0?t.fr/t.pr*100:null;
    t.projAch=(t.pr>0&&t.pjr>0)?t.pjr/t.pr*100:null;
    t.pct=t.fr>0?t.al/t.fr*100:0;
    t.factPct=t.fr>0?t.fl/t.fr*100:0;
    t.devPp=t.fr>0?(t.factPct-t.pct):0;
    return t;
  };
  const pfAchCell=(ach)=>({text:ach!=null?ach.toFixed(1)+'%':'—',options:{align:'right',bold:true,color:ach==null?C.muted:(ach>=100?'10B981':ach>=90?'F59E0B':'EF4444'),fill:C.cardBg}});
  const pfLossCell=(t)=>{
    const fp=t.factPct,dp=t.devPp;
    return (fp!=null&&t.pct!=null&&dp)?{text:[{text:fp.toFixed(2)+'%  ',options:{color:C.textColor}},{text:(dp>0?'▲ +':'▼ −')+Math.abs(dp).toFixed(2),options:{color:dp>0?'EF4444':'10B981',bold:true}}],options:{align:'right',fill:C.cardBg}}:{text:(fp!=null?fp.toFixed(2)+'%':'—'),options:{align:'right',color:C.textColor,fill:C.cardBg}};
  };
  const addPlanFactSlide=()=>{
    if(!pfRows.length)return;
    const pm=pfMonth,pw=pfWeek,isWeek=pfMode==='week',pf=pfRows;
    const periodTitle=isWeek?('Неделя '+weekLabel(pw)):monthLabel(pm);
    const subText=isWeek
      ?('Факт за неделю · дней с данными: '+weekDaysCount(pw)+'. План — пропорционально дням недели.')
      :('Факт с 1 по '+(function(){let mx='';S.sales.forEach(function(r){if(monthKeyOf(r.Date)===pm){const dd=fD(r.Date);if(dd>mx)mx=dd;}});return mx?new Date(mx).toLocaleDateString('ru-RU'):'—';})()+' · дней с данными: '+monthDaysWithData(pm)+' из '+daysInMonthOf(pm)+'. План — на весь месяц.');
    const tot=buildPfTotals(pf);
    const cards=[['План выручки',fM(tot.pr)],['Факт выручки',fM(tot.fr)],['Выполнение',(tot.ach!=null?tot.ach.toFixed(1)+'%':'—')],['Бюджет потерь',fM(tot.al)],['Факт потери',fM(tot.fl)]];
    const headOpt={bold:true,color:'FFFFFF',fill:'667EEA',valign:'middle'};
    if(isMultiTU){
      setLoadingStage('Формирую презентацию…','План-факт: '+periodTitle+' ('+pf.length+' объектов)');
      const byTU={};
      pf.forEach(r=>{const tu=r.tu||'Без ТУ';if(!byTU[tu])byTU[tu]=[];byTU[tu].push(r);});
      const tuSummary=Object.keys(byTU).sort((a,b)=>a.localeCompare(b,'ru')).map(tu=>Object.assign({tu,count:byTU[tu].length},buildPfTotals(byTU[tu]))).sort((a,b)=>(a.ach==null?999:a.ach)-(b.ach==null?999:b.ach));
      const tuPages=[];for(let i=0;i<tuSummary.length;i+=14)tuPages.push(tuSummary.slice(i,i+14));
      tuPages.forEach((chunk,pi)=>{
        const sl=newSlide('План-факт · '+periodTitle+' · сводка по ТУ'+(tuPages.length>1?' · часть '+(pi+1)+'/'+tuPages.length:''));
        if(pi===0){
          cards.forEach((c,i)=>{const x=0.45+i*2.5;sl.addShape(pptx.ShapeType.roundRect,{x,y:0.92,w:2.35,h:0.95,fill:{color:C.cardBg},line:{color:C.cardLine},rectRadius:0.06});pptxText(sl,c[0],x+0.12,1.00,2.1,0.26,{fontSize:9,color:C.muted});pptxText(sl,c[1],x+0.12,1.30,2.1,0.48,{fontSize:15,bold:true,color:C.textColor});});
          pptxText(sl,subText+' · ТУ: '+tuSummary.length+' · объектов: '+pf.length,0.45,1.94,12.45,0.22,{fontSize:9,color:C.muted});
        }
        const hdr=[
          {text:'ТУ',options:Object.assign({},headOpt,{align:'left'})},
          {text:'Об.',options:Object.assign({},headOpt,{align:'right'})},
          {text:'План',options:Object.assign({},headOpt,{align:'right'})},
          {text:'Факт',options:Object.assign({},headOpt,{align:'right'})},
          {text:'Выполн.',options:Object.assign({},headOpt,{align:'right'})},
          ...(!isWeek?[{text:'Прогноз',options:Object.assign({},headOpt,{align:'right'})}]:[]),
          {text:'Норма спис.',options:Object.assign({},headOpt,{align:'right'})},
          {text:'Факт %, потери',options:Object.assign({},headOpt,{align:'right'})}
        ];
        const tbl=[hdr];
        chunk.forEach(g=>{
          tbl.push([
            {text:pptxTrim(g.tu,28),options:{bold:true,color:C.textColor,fill:C.cardBg}},
            {text:String(g.count),options:{align:'right',color:C.muted,fill:C.cardBg}},
            {text:fM(g.pr),options:{align:'right',color:C.textColor,fill:C.cardBg}},
            {text:fM(g.fr),options:{align:'right',color:C.textColor,fill:C.cardBg}},
            pfAchCell(g.ach),
            ...(!isWeek?[{text:(g.projAch!=null?g.projAch.toFixed(1)+'%':'—'),options:{align:'right',color:C.muted,fill:C.cardBg}}]:[]),
            {text:(g.fr>0?g.pct.toFixed(2)+'%':'—'),options:{align:'right',color:C.textColor,fill:C.cardBg}},
            pfLossCell(g)
          ]);
        });
        if(pi===tuPages.length-1){
          tbl.push([
            {text:'ИТОГО',options:{bold:true,color:'FFFFFF',fill:'4F46E5'}},
            {text:String(pf.length),options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}},
            {text:fM(tot.pr),options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}},
            {text:fM(tot.fr),options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}},
            {text:(tot.ach!=null?tot.ach.toFixed(1)+'%':'—'),options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}},
            ...(!isWeek?[{text:(tot.projAch!=null?tot.projAch.toFixed(1)+'%':'—'),options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}}]:[]),
            {text:(tot.fr>0?tot.pct.toFixed(2)+'%':'—'),options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}},
            {text:tot.factPct.toFixed(2)+'%',options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}}
          ]);
        }
        const colW=isWeek?[2.45,0.70,1.65,1.65,1.20,1.45,3.35]:[2.30,0.65,1.55,1.55,1.15,1.05,1.35,2.85];
        sl.addTable(tbl,{x:0.45,y:pi===0?2.22:1.05,w:12.45,colW,fontSize:9,fontFace:'Segoe UI',color:C.textColor,border:{type:'solid',color:C.cardLine,pt:0.5},rowH:0.32,valign:'middle'});
        footer(sl);
      });
      const sortedPf=pf.slice().sort((a,b)=>{const x=a.total||{},y=b.total||{};return (x.ach==null?999:x.ach)-(y.ach==null?999:y.ach);});
      const perObj=14,objChunks=[];for(let i=0;i<sortedPf.length;i+=perObj)objChunks.push(sortedPf.slice(i,i+perObj));
      objChunks.forEach((chunk,ci)=>{
        const sl=newSlide('План-факт · '+periodTitle+' · объекты (часть '+(ci+1)+'/'+objChunks.length+')');
        pptxText(sl,'Всего объектов: '+pf.length+' · выбрано ТУ: '+tuSummary.length+' · сортировка по % выполнения (от отстающих)',0.45,0.82,12.45,0.24,{fontSize:9.5,color:C.muted});
        const hdr=[
          {text:'Объект',options:Object.assign({},headOpt,{align:'left'})},
          {text:'ТУ',options:Object.assign({},headOpt,{align:'left'})},
          {text:'План',options:Object.assign({},headOpt,{align:'right'})},
          {text:'Факт',options:Object.assign({},headOpt,{align:'right'})},
          {text:'Выполн.',options:Object.assign({},headOpt,{align:'right'})},
          ...(!isWeek?[{text:'Прогноз',options:Object.assign({},headOpt,{align:'right'})}]:[]),
          {text:'Норма спис.',options:Object.assign({},headOpt,{align:'right'})},
          {text:'Факт %, потери',options:Object.assign({},headOpt,{align:'right'})}
        ];
        const tbl=[hdr];
        chunk.forEach(r=>{
          const t=r.total||{};
          tbl.push([
            {text:pptxTrim(r.store,28),options:{color:C.textColor,fill:C.cardBg}},
            {text:pptxTrim(r.tu||'—',18),options:{color:C.muted,fill:C.cardBg}},
            {text:fM(t.planRev||0),options:{align:'right',color:C.textColor,fill:C.cardBg}},
            {text:fM(t.factRev||0),options:{align:'right',color:C.textColor,fill:C.cardBg}},
            pfAchCell(t.ach),
            ...(!isWeek?[{text:(t.projAch!=null?t.projAch.toFixed(1)+'%':'—'),options:{align:'right',color:C.muted,fill:C.cardBg}}]:[]),
            {text:(t.pct!=null?t.pct.toFixed(2)+'%':'—'),options:{align:'right',color:C.textColor,fill:C.cardBg}},
            pfLossCell(t)
          ]);
        });
        const colW=isWeek?[2.65,1.75,1.55,1.55,1.15,1.40,2.40]:[2.45,1.55,1.45,1.45,1.10,1.00,1.35,2.10];
        sl.addTable(tbl,{x:0.45,y:1.16,w:12.45,colW,fontSize:8.5,fontFace:'Segoe UI',color:C.textColor,border:{type:'solid',color:C.cardLine,pt:0.5},rowH:0.34,valign:'middle'});
        footer(sl);
      });
      return;
    }
    const sl=newSlide('План-факт · '+periodTitle+(isWeek?' · пропорция':' · накопительно с 1 числа'));
    pptxText(sl,subText,0.45,2.02,12.4,0.22,{fontSize:9,color:C.muted});
    cards.forEach((c,i)=>{const x=0.45+i*2.5;sl.addShape(pptx.ShapeType.roundRect,{x:x,y:1.0,w:2.35,h:1.0,fill:{color:C.cardBg},line:{color:C.cardLine},rectRadius:0.06});pptxText(sl,c[0],x+0.12,1.08,2.1,0.3,{fontSize:9,color:C.muted});pptxText(sl,c[1],x+0.12,1.4,2.1,0.5,{fontSize:16,bold:true,color:C.textColor});});
    const sortedPf=pf.slice().sort((a,b)=>{const x=a.total||{},y=b.total||{};return (x.ach==null?999:x.ach)-(y.ach==null?999:y.ach);});
    const per1=14,chunks1=[];for(let i=0;i<sortedPf.length;i+=per1)chunks1.push(sortedPf.slice(i,i+per1));
    chunks1.forEach((chunk,ci)=>{
      const target=ci===0?sl:newSlide('План-факт · '+periodTitle+' · часть '+(ci+1)+'/'+chunks1.length);
      if(ci>0)pptxText(target,subText,0.45,0.82,12.4,0.22,{fontSize:9,color:C.muted});
      const tbl=[[
        {text:'Объект',options:headOpt},
        {text:'План',options:Object.assign({align:'right'},headOpt)},
        {text:'Факт',options:Object.assign({align:'right'},headOpt)},
        {text:'Выполн.',options:Object.assign({align:'right'},headOpt)},
        ...(!isWeek?[{text:'Прогноз',options:Object.assign({align:'right'},headOpt)}]:[]),
        {text:'Норма списания',options:Object.assign({align:'right'},headOpt)},
        {text:'Факт %, потери',options:Object.assign({align:'right'},headOpt)}
      ]];
      chunk.forEach(r=>{const t=r.total||{};
        tbl.push([
          {text:pptxTrim(r.store,36),options:{color:C.textColor,fill:C.cardBg}},
          {text:fM(t.planRev||0),options:{align:'right',color:C.textColor,fill:C.cardBg}},
          {text:fM(t.factRev||0),options:{align:'right',color:C.textColor,fill:C.cardBg}},
          pfAchCell(t.ach),
          ...(!isWeek?[{text:(t.projAch!=null?t.projAch.toFixed(1)+'%':'—'),options:{align:'right',color:C.muted,fill:C.cardBg}}]:[]),
          {text:(t.pct!=null?t.pct.toFixed(2)+'%':'—'),options:{align:'right',color:C.textColor,fill:C.cardBg}},
          pfLossCell(t)
        ]);
      });
      target.addTable(tbl,{x:0.45,y:2.25,w:12.45,fontSize:9,fontFace:'Segoe UI',color:C.textColor,border:{type:'solid',color:C.cardLine,pt:0.5},fill:{color:C.cardBg},rowH:chunks1.length===1?0.32:0.31,valign:'middle'});
      footer(target);
    });
  };
  const addMultiClusterSlides=(st)=>{
    const selectedWeeks=[...SEL.clWeeks];
    const kokSales=S.sales.filter(x=>x.Category==='КОК'&&(!selectedWeeks.length||selectedWeeks.includes(x.Week)));
    const byStoreKok={};
    kokSales.forEach(x=>{if(!byStoreKok[x.Store])byStoreKok[x.Store]=new Set();byStoreKok[x.Store].add(x.PLU_ID);});
    const stats=[];let totReq=0,totOk=0;
    st.forEach(store=>{
      const tuRow=(S.tu&&S.tu[store])||{};
      const tu=pick(tuRow,'ТУ')||storeTuMap[store]||'Без ТУ';
      const cl=normLower(pick(tuRow,'Уровень кластеризации'));
      if(!cl)return;
      const allowed=CL_H[cl]||[];
      const req=S.cluster.filter(p=>allowed.includes(p['Ассортиментный кластер'])&&!excludedPLUs.has(p['PLU ИД']));
      const sold=byStoreKok[store]||new Set();
      let ok=0;req.forEach(p=>{if(sold.has(p['PLU ИД']))ok++;});
      const bad=req.length-ok;
      const comp=req.length>0?(ok/req.length*100):0;
      stats.push({store,tu,cl,required:req.length,ok,bad,comp,dev:100-comp});
      totReq+=req.length;totOk+=ok;
    });
    if(!stats.length)return;
    const totComp=totReq>0?(totOk/totReq*100):0;
    const totDev=100-totComp;
    const byTU={};
    stats.forEach(x=>{
      if(!byTU[x.tu])byTU[x.tu]={tu:x.tu,stores:0,violStores:0,ok:0,req:0};
      byTU[x.tu].stores++;if(x.bad>0)byTU[x.tu].violStores++;
      byTU[x.tu].ok+=x.ok;byTU[x.tu].req+=x.required;
    });
    const tuList=Object.values(byTU).map(g=>Object.assign(g,{comp:g.req>0?(g.ok/g.req*100):0})).sort((a,b)=>a.comp-b.comp);
    const violStores=stats.filter(x=>x.bad>0).sort((a,b)=>a.comp-b.comp||b.bad-a.bad);
    const headOpt={bold:true,color:'FFFFFF',fill:'667EEA',valign:'middle'};
    const tuPages=[];for(let i=0;i<tuList.length;i+=10)tuPages.push(tuList.slice(i,i+10));
    tuPages.forEach((chunk,pi)=>{
      const sl=newSlide('Кластеризация — сводка по ТУ'+(tuPages.length>1?' · часть '+(pi+1)+'/'+tuPages.length:''));
      if(pi===0){
        kpiCards(sl,0.90,[
          ['Соблюдение',totComp.toFixed(1)+'%',pptxCompColor(totComp)],
          ['Отклонение',totDev.toFixed(1)+'%','F59E0B'],
          ['Соблюдено / Всего',totOk+' / '+totReq,'667EEA'],
          ['С нарушениями',violStores.length+' / '+stats.length,'EF4444']
        ]);
      }
      const tbl=[[
        {text:'ТУ',options:Object.assign({},headOpt,{align:'left'})},
        {text:'Объектов',options:Object.assign({},headOpt,{align:'right'})},
        {text:'С нар.',options:Object.assign({},headOpt,{align:'right'})},
        {text:'Соблюдено',options:Object.assign({},headOpt,{align:'right'})},
        {text:'Всего поз.',options:Object.assign({},headOpt,{align:'right'})},
        {text:'Соблюдение',options:Object.assign({},headOpt,{align:'right'})},
        {text:'Отклонение',options:Object.assign({},headOpt,{align:'right'})}
      ]];
      chunk.forEach(g=>{
        tbl.push([
          {text:pptxTrim(g.tu,30),options:{bold:true,color:C.textColor,fill:C.cardBg}},
          {text:String(g.stores),options:{align:'right',color:C.textColor,fill:C.cardBg}},
          {text:String(g.violStores),options:{align:'right',bold:g.violStores>0,color:g.violStores>0?'EF4444':'10B981',fill:C.cardBg}},
          {text:String(g.ok),options:{align:'right',color:C.textColor,fill:C.cardBg}},
          {text:String(g.req),options:{align:'right',color:C.muted,fill:C.cardBg}},
          {text:g.comp.toFixed(1)+'%',options:{align:'right',bold:true,color:pptxCompColor(g.comp),fill:C.cardBg}},
          {text:(100-g.comp).toFixed(1)+'%',options:{align:'right',color:C.muted,fill:C.cardBg}}
        ]);
      });
      if(pi===tuPages.length-1){
        tbl.push([
          {text:'ИТОГО',options:{bold:true,color:'FFFFFF',fill:'4F46E5'}},
          {text:String(stats.length),options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}},
          {text:String(violStores.length),options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}},
          {text:String(totOk),options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}},
          {text:String(totReq),options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}},
          {text:totComp.toFixed(1)+'%',options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}},
          {text:totDev.toFixed(1)+'%',options:{align:'right',bold:true,color:'FFFFFF',fill:'4F46E5'}}
        ]);
      }
      sl.addTable(tbl,{x:0.45,y:pi===0?2.58:1.05,w:12.45,colW:[3.15,1.35,1.25,1.65,1.65,1.75,1.65],fontSize:9.5,fontFace:'Segoe UI',color:C.textColor,border:{type:'solid',color:C.cardLine,pt:0.5},rowH:0.34,valign:'middle'});
      footer(sl);
    });
    if(!violStores.length){
      const slOk=newSlide('Кластеризация — нарушений не выявлено');
      slOk.addShape(pptx.ShapeType.roundRect,{x:0.8,y:2.0,w:11.73,h:2.6,fill:{color:C.cardBg},line:{color:'10B981',width:1.5},rectRadius:0.1});
      pptxText(slOk,'✔ Все проверенные объекты соблюдают ассортиментную матрицу (100%)',1.1,2.65,11.1,0.7,{fontSize:18,bold:true,color:'10B981',align:'center',valign:'middle'});
      pptxText(slOk,'Проверено объектов: '+stats.length+' · позиций: '+totReq,1.1,3.55,11.1,0.4,{fontSize:12,color:C.muted,align:'center'});
      footer(slOk);
      return;
    }
    const maxViol=42,shownViol=violStores.slice(0,maxViol);
    const vPages=[];for(let i=0;i<shownViol.length;i+=14)vPages.push(shownViol.slice(i,i+14));
    vPages.forEach((chunk,pi)=>{
      const sl=newSlide('Кластеризация — объекты с нарушениями'+(vPages.length>1?' · часть '+(pi+1)+'/'+vPages.length:''));
      const note=violStores.length>maxViol
        ?('Показаны '+maxViol+' объектов с наибольшими отклонениями из '+violStores.length+' проблемных (всего проверено '+stats.length+')')
        :('Объектов с нарушениями: '+violStores.length+' из '+stats.length+' · сортировка от наименьшего соблюдения');
      pptxText(sl,note,0.45,0.82,12.45,0.26,{fontSize:9.5,color:C.muted});
      const tbl=[[
        {text:'Объект',options:Object.assign({},headOpt,{align:'left'})},
        {text:'ТУ',options:Object.assign({},headOpt,{align:'left'})},
        {text:'Уровень',options:Object.assign({},headOpt,{align:'left'})},
        {text:'Соблюдено / Всего',options:Object.assign({},headOpt,{align:'right'})},
        {text:'Нарушений',options:Object.assign({},headOpt,{align:'right'})},
        {text:'Соблюдение',options:Object.assign({},headOpt,{align:'right'})},
        {text:'Отклонение',options:Object.assign({},headOpt,{align:'right'})}
      ]];
      chunk.forEach(x=>{
        tbl.push([
          {text:pptxTrim(x.store,28),options:{color:C.textColor,fill:C.cardBg}},
          {text:pptxTrim(x.tu,20),options:{color:C.muted,fill:C.cardBg}},
          {text:x.cl,options:{color:C.muted,fill:C.cardBg}},
          {text:x.ok+' / '+x.required,options:{align:'right',color:C.textColor,fill:C.cardBg}},
          {text:String(x.bad),options:{align:'right',bold:true,color:'EF4444',fill:C.cardBg}},
          {text:x.comp.toFixed(1)+'%',options:{align:'right',bold:true,color:pptxCompColor(x.comp),fill:C.cardBg}},
          {text:x.dev.toFixed(1)+'%',options:{align:'right',color:C.muted,fill:C.cardBg}}
        ]);
      });
      sl.addTable(tbl,{x:0.45,y:1.16,w:12.45,colW:[2.80,1.75,1.45,1.75,1.20,1.75,1.75],fontSize:9,fontFace:'Segoe UI',color:C.textColor,border:{type:'solid',color:C.cardLine,pt:0.5},rowH:0.35,valign:'middle'});
      footer(sl);
    });
  };
  const _pptxSkippedPanels=new Set();
  try{
    for(const tab of included){
      setLoadingStage('Формирую презентацию…','Вкладка: '+tab.name);
      if(tab.id==='cluster'){
        let st=[...SEL.clStore];
        if(SEL.tu.size>0){const tuStores=Object.keys(S.tu).filter(s=>SEL.tu.has(normKey(pick(S.tu[s],'ТУ'))));st=st.filter(s=>tuStores.includes(s));if(!st.length)st=tuStores;}
        else if(!st.length&&SEL.store.size>0){st=[...SEL.store];}
        else if(!st.length){st=Object.keys(S.tu);}
        SEL.clStore=new Set(st);
        const wk=document.getElementById('f-week');if(wk&&wk.value!=='all')SEL.clWeeks=new Set((typeof wkNormTokens==='function'?wkNormTokens(wk.value):String(wk.value)).split(','));
        addPlanFactSlide();
        if(!S.cluster.length||!st.length)continue;
        if(isMultiTU&&st.length>15){addMultiClusterSlides(st);continue;}
      }
      const btn=document.querySelector(`[data-tab="${tab.id}"]`);
      if(!btn)continue;
      if(tab.id==='network'&&isMultiTU){
        NETWORK_STATE.subtab='overview';NETWORK_STATE.level='network';NETWORK_STATE.selectedTU=null;NETWORK_STATE.selectedCity=null;NETWORK_STATE.selectedStore=null;
      }
      const catRows=tab.cat?getFiltered(tab.cat):rows;
      const catStoreCount=tab.cat?new Set(catRows.map(r=>r.Store)).size:0;
      const nativeCatMode=!!(tab.cat&&isMultiTU&&catStoreCount>12);
      const w1v=(tab.id==='ge'||tab.id==='kok'||tab.id==='coffee'||tab.id==='bakery')&&document.getElementById('c-w1')?document.getElementById('c-w1').value:'';
      const w2v=(tab.id==='ge'||tab.id==='kok'||tab.id==='coffee'||tab.id==='bakery')&&document.getElementById('c-w2')?document.getElementById('c-w2').value:'';
      const compRows=(w1v&&w2v)?(typeof getFilteredForComparison==='function'?getFilteredForComparison(tab.cat):catRows).filter(r=>String(r.Week)===String(w1v)||String(r.Week)===String(w2v)):[];
      const compStoreCount=new Set(compRows.map(r=>r.Store)).size;
      const nativeCompMode=!!(isMultiTU&&w1v&&w2v&&compStoreCount>12);
      if(tab.id==='ge'||tab.id==='kok'||tab.id==='coffee'||tab.id==='bakery'){
        const cEl=document.getElementById('c-'+tab.id);if(cEl)cEl.innerHTML='';
        if(nativeCatMode){
          window._pptxRenderOpts={skipTables:(!w1v||!w2v||nativeCompMode),skipDetailTables:true};
          _pptxSkippedPanels.add('c-'+tab.id);
        }
      }
      btn.click();
      await new Promise(r=>setTimeout(r,1100));
      window._pptxRenderOpts=null;
      const panel=document.getElementById('c-'+tab.id);
      if(!panel)continue;
      await waitForCharts();
      let cap=null,R=null;
      if(tab.id!=='cluster'&&!(tab.id==='network'&&isMultiTU)){
        const capOpts=nativeCatMode?{excludeSelector:'.week-comp-wrap,.table-card'}:null;
        cap=await capturePanelClean(panel,capOpts);
        canvasRef=cap;R=cap.regions;
      }
      const a=agg(catRows);
      if(tab.id==='main'){
        let sl=newSlide('Главная — ключевые показатели и динамика');
        placeImg(sl,cap.canvas,R.kpi,{x:0.4,y:0.85,w:12.53,h:1.0});
        let cy=1.95;
        if(R.comp){placeImg(sl,cap.canvas,R.comp,{x:0.4,y:1.9,w:12.53,h:0.95});cy=2.95;}
        const ch=7.05-cy-0.1;
        placeImg(sl,cap.canvas,R.charts['main-cd'],{x:0.4,y:cy,w:6.16,h:ch});
        placeImg(sl,cap.canvas,R.charts['main-cs'],{x:6.77,y:cy,w:6.16,h:ch});
        footer(sl);
        if(R.charts['main-ctr']||R.charts['main-ctl']){
          const sl2=newSlide('Главная — топ-10 по выручке и списаниям');
          placeImg(sl2,cap.canvas,R.charts['main-ctr'],{x:0.4,y:0.95,w:6.16,h:6.0});
          placeImg(sl2,cap.canvas,R.charts['main-ctl'],{x:6.77,y:0.95,w:6.16,h:6.0});
          footer(sl2);
        }
        objectsSlides(isMultiTU?'Главная — рейтинг объектов':'Главная — объекты территории',a);
      }else if(tab.id==='network'&&isMultiTU){
        await addNetworkSlides(panel);
        if(originalTab!=='network')panel.innerHTML='';
      }else if(tab.id==='ge'||tab.id==='kok'||tab.id==='coffee'||tab.id==='bakery'){
        const px=tab.id;
        let sl=newSlide(tab.name+' — ключевые показатели и динамика');
        placeImg(sl,cap.canvas,R.kpi,{x:0.4,y:0.85,w:12.53,h:1.0});
        placeImg(sl,cap.canvas,R.charts[px+'-cd'],{x:0.4,y:2.0,w:12.53,h:4.95});
        footer(sl);
        if(R.charts[px+'-ctr']||R.charts[px+'-ctl']){
          const sl2=newSlide(tab.name+' — топ-10 по выручке и списаниям');
          placeImg(sl2,cap.canvas,R.charts[px+'-ctr'],{x:0.4,y:0.95,w:6.16,h:6.0});
          placeImg(sl2,cap.canvas,R.charts[px+'-ctl'],{x:6.77,y:0.95,w:6.16,h:6.0});
          footer(sl2);
        }
        objectsSlides(tab.name+(isMultiTU?' — рейтинг объектов':' — объекты территории'),a);
        if(nativeCatMode){
          buildNativeMatrixSlides(catRows,tab,storeTuMap,C,newSlide,footer,pptx);
        }else{
          const matrices=R.tables.filter(t=>/по объектам и дням/i.test(t.title));
          if(matrices.length){
            sl=newSlide(tab.name+' — '+(tab.id==='coffee'?'чашки по объектам и дням':'выручка и потери по объектам и дням'));
            const m1=placeImg(sl,cap.canvas,matrices[0].region,{x:0.4,y:0.95,w:12.53,h:matrices.length>=2?3.0:6.0});
            if(matrices.length>=2){placeImg(sl,cap.canvas,matrices[1].region,{x:0.4,y:(m1?m1.y+m1.h+0.3:3.95),w:12.53,h:3.0});}
            footer(sl);
          }
        }
        if(nativeCompMode){
          buildNativeWeekCompSlides(tab,w1v,w2v,storeTuMap,C,newSlide,footer,pptx);
        }else{
          const weeks=R.weeks.filter(w=>!/Выберите две недели/i.test(w.text));
          const weekTitles=tab.id==='coffee'?['сравнение по чашкам']:['сравнение выручки по неделям','сравнение потерь по неделям'];
          weeks.forEach((w,i)=>{sl=newSlide(tab.name+' — '+(weekTitles[i]||'сравнение по неделям'));placeImg(sl,cap.canvas,w.region,{x:0.4,y:0.9,w:12.53,h:6.0});footer(sl);});
        }
      }else if(tab.id==='cluster'){
        const clStores=[...SEL.clStore];
        if(!S.cluster.length||!clStores.length)continue;
        if(isMultiTU&&clStores.length>15){
          addMultiClusterSlides(clStores);
        }else{
          const sumEl=panel.querySelector('#cluster-summary-block');
          if(sumEl){const cv=await captureBlockClean(sumEl);const sl=newSlide('Кластеризация — сводная по территории');placeImg(sl,cv,{x:0,y:0,w:cv.width,h:cv.height},{x:0.4,y:0.9,w:12.53,h:6.0});footer(sl);}
          const blocks=[...panel.querySelectorAll('.cluster-store-block')];
          for(const sb of blocks){const h3=sb.querySelector('.cluster-store-header h3');const title=h3?h3.textContent.trim():'Объект';const cv=await captureBlockClean(sb);const sl=newSlide('Кластеризация — '+title.split('·')[0].trim());placeImg(sl,cv,{x:0,y:0,w:cv.width,h:cv.height},{x:0.4,y:0.9,w:12.53,h:6.0});footer(sl);}
        }
      }else{
        const sl=newSlide(tab.name);placeImg(sl,cap.canvas,{x:0,y:0,w:cap.canvas.width,h:cap.canvas.height},{x:0.4,y:0.9,w:12.53,h:6.0});footer(sl);
      }
      if(tab.id==='ge'||tab.id==='kok'||tab.id==='coffee'||tab.id==='bakery'){
        if(tab.id!==originalTab&&_pptxSkippedPanels.has('c-'+tab.id)){panel.innerHTML='';_pptxSkippedPanels.delete('c-'+tab.id);}
      }
    }
  }finally{
    window._pptxRenderOpts=null;
    _pptxSkippedPanels.forEach(id=>{if(id!=='c-'+originalTab){const el=document.getElementById(id);if(el)el.innerHTML='';}});
    try{if(typeof Chart!=='undefined'&&prevAnim!==undefined)Chart.defaults.animation=prevAnim;}catch(e){}
    SEL.clStore=originalClStore;SEL.clWeeks=originalClWeeks;
    NETWORK_STATE.subtab=origNetState.subtab;NETWORK_STATE.level=origNetState.level;NETWORK_STATE.selectedTU=origNetState.selectedTU;NETWORK_STATE.selectedCity=origNetState.selectedCity;NETWORK_STATE.selectedStore=origNetState.selectedStore;
    const back=document.querySelector(`[data-tab="${originalTab}"]`);if(back)back.click();
    await new Promise(r=>setTimeout(r,300));
  }
  /* Финальный слайд: куда идти за детализацией */
  {
    const sl=pptx.addSlide();sl.background={color:C.bg};
    sl.addShape(pptx.ShapeType.rect,{x:0.6,y:1.0,w:12.13,h:5.5,fill:{color:'667EEA'},line:{color:'667EEA'}});
    sl.addShape(pptx.ShapeType.rect,{x:0.6,y:1.0,w:12.13,h:0.12,fill:{color:'A5B4FC'},line:{color:'A5B4FC'}});
    pptxText(sl,'Нужна более детальная информация?',1.0,1.45,11.3,0.65,{fontSize:30,bold:true,color:'FFFFFF'});
    if(selectedTUList.length<=1){
      const tuVal=selectedTUList[0]||'';
      const fio=getTuManager(tuVal);
      pptxText(sl,'Дашборд показывает сводные данные. За детализацией по объектам, позициям и дням обращайтесь к своему территориальному управляющему:',1.0,2.35,11.3,0.95,{fontSize:16,color:'E0E7FF'});
      sl.addShape(pptx.ShapeType.roundRect,{x:1.0,y:3.75,w:11.3,h:1.6,fill:{color:'FFFFFF'},line:{color:'FFFFFF'},rectRadius:0.1});
      pptxText(sl,fio||tuVal||'Ваш ТУ',1.3,3.90,10.7,0.85,{fontSize:30,bold:true,color:'667EEA',align:'center',valign:'middle'});
      if(fio&&tuVal)pptxText(sl,'ТУ: '+tuVal,1.3,4.80,10.7,0.4,{fontSize:14,color:'6B7280',align:'center'});
    }else if(selectedTUList.length<=4){
      pptxText(sl,'За детализацией по объектам, позициям и дням обращайтесь к территориальным управляющим выбранных ТУ:',1.0,2.30,11.3,0.85,{fontSize:16,color:'E0E7FF'});
      const cols=selectedTUList.length===3?3:2,cardW=cols===3?3.55:5.45,gap=0.30,xStart=1.0;
      selectedTUList.forEach((tu,i)=>{
        const col=i%cols,row=Math.floor(i/cols);
        const cx=xStart+col*(cardW+gap),cy=selectedTUList.length===2?3.75:(3.45+row*1.35),ch=selectedTUList.length===2?1.65:1.18;
        sl.addShape(pptx.ShapeType.roundRect,{x:cx,y:cy,w:cardW,h:ch,fill:{color:'FFFFFF'},line:{color:'FFFFFF'},rectRadius:0.08});
        const fio=getTuManager(tu);
        pptxText(sl,pptxTrim(fio||tu,34),cx+0.18,cy+0.16,cardW-0.36,ch*0.52,{fontSize:selectedTUList.length===2?18:15,bold:true,color:'667EEA',align:'center',valign:'middle'});
        pptxText(sl,'ТУ: '+pptxTrim(tu,38),cx+0.18,cy+ch*0.60,cardW-0.36,ch*0.32,{fontSize:11,color:'6B7280',align:'center',valign:'middle'});
      });
    }else{
      pptxText(sl,'Выбрано территорий: '+selectedTUList.length+'. За детализацией обращайтесь к территориальным управляющим:',1.0,2.25,11.3,0.80,{fontSize:16,color:'E0E7FF'});
      sl.addShape(pptx.ShapeType.roundRect,{x:1.0,y:3.30,w:11.3,h:2.25,fill:{color:'FFFFFF'},line:{color:'FFFFFF'},rectRadius:0.1});
      const shown=selectedTUList.slice(0,10);
      const perCol=5;
      shown.forEach((tu,i)=>{
        const col=i<perCol?0:1,row=i%perCol;
        const cx=1.30+col*5.45,cy=3.45+row*0.38;
        const fio=getTuManager(tu);
        const txt='• '+pptxTrim(tu,26)+(fio?(' — '+pptxTrim(fio,24)):'');
        pptxText(sl,txt,cx,cy,5.15,0.32,{fontSize:11.5,bold:!fio,color:fio?'1F2937':'667EEA',valign:'middle'});
      });
      if(selectedTUList.length>10){
        pptxText(sl,'… и ещё '+(selectedTUList.length-10)+' ТУ (полный список — на титульном слайде)',1.30,5.22,10.7,0.28,{fontSize:10,color:'6B7280',align:'center'});
      }
    }
    pptxText(sl,'Спасибо за работу!',1.0,5.85,11.3,0.5,{fontSize:18,bold:true,color:'FFFFFF',align:'center'});
  }
  return pptx;
}
function updatePptxButton(){
  const b=document.getElementById('btn-pptx');if(!b)return;
  const ok=S.sales.length>0;
  b.disabled=!ok;
  b.style.opacity=ok?'':'0.45';
  b.style.cursor=ok?'':'not-allowed';
  const n=SEL.tu.size;
  b.title=!ok
    ?'Загрузите данные для формирования презентации'
    :(n===1
      ?'Сформировать презентацию PowerPoint по выбранному ТУ'
      :(n>1
        ?'Сформировать сводную презентацию PowerPoint по выбранным ТУ ('+n+')'
        :'Сформировать сводную презентацию PowerPoint по всем ТУ'));
}
function showPptxConfirm(step){
  const m=document.getElementById('pptx-confirm-modal');
  const txt=document.getElementById('pptx-confirm-text');
  const btns=document.getElementById('pptx-confirm-buttons');
  if(!m)return;
  const tuCnt=SEL.tu.size;
  const scopeNote=tuCnt>1?'<br><span style="font-size:13px;color:#6b7280">Режим: <b>сводная презентация по '+tuCnt+' ТУ</b></span><br>':(tuCnt===0&&getPresentationSelectedTUs().length>1?'<br><span style="font-size:13px;color:#6b7280">Режим: <b>сводная презентация по всем ТУ ('+getPresentationSelectedTUs().length+')</b></span><br>':'');
  if(step===1){
    txt.innerHTML='Вы настроили <b>тонкую кластеризацию</b> под свою территорию?'+scopeNote;
    btns.innerHTML='<button class="btn-confirm yes" onclick="pptxConfirmAnswer(1,true)">Да, настроил</button><button class="btn-confirm no" onclick="pptxConfirmAnswer(1,false)">Нет</button>';
  }else{
    txt.innerHTML='Оставляем <b>общую кластеризацию</b>?'+scopeNote;
    btns.innerHTML='<button class="btn-confirm yes" onclick="pptxConfirmAnswer(2,true)">Да, оставляем</button><button class="btn-confirm no" onclick="pptxConfirmAnswer(2,false)">Нет, отмена</button>';
  }
  m.style.display='flex';
}
function closePptxConfirm(){const m=document.getElementById('pptx-confirm-modal');if(m)m.style.display='none';}
function pptxConfirmAnswer(step,yes){
  if(step===1){if(yes){closePptxConfirm();runPresentation();}else{showPptxConfirm(2);}}
  else{closePptxConfirm();if(yes)runPresentation();}
}
async function exportPresentation(){
  if(!S.sales.length){alert('Нет данных для презентации.');return;}
  if(typeof PptxGenJS==='undefined'){alert('Библиотека PowerPoint не загружена.');return;}
  if(S.demo)alert('ВНИМАНИЕ: презентация будет сформирована по синтетическим демо-данным.');
  showPptxConfirm(1);
}
async function runPresentation(){
  const tuCnt=SEL.tu.size||(typeof getPresentationSelectedTUs==='function'?getPresentationSelectedTUs().length:0);
  showLoading('Формирую презентацию…',tuCnt>1?('Сводная презентация по '+tuCnt+' ТУ'): 'Собираю слайды по вкладкам');
  try{
    await nextFrame();
    const pptx=await buildPresentation();
    const suffix=tuCnt>1?(SEL.tu.size>1?(SEL.tu.size+'_'+(SEL.tu.size<5?'ТУ':'территорий')):'все_ТУ')+'_'+new Date().toISOString().split('T')[0]:new Date().toISOString().split('T')[0];
    const fileName='Аналитический_отчёт_'+suffix+'.pptx';
    await pptx.writeFile({fileName});
    hideLoading();
    alert('Презентация сохранена: '+fileName);
  }catch(err){hideLoading();alert('Не удалось создать презентацию: '+err.message);}
}"""

h = h[:s_idx] + NEW_PRES_BLOCK + h[e_idx:]

# ---------- 4. renderPlan: сохранение выбранной недели S.pfWeek ----------
rep(
    """  let week=pfVal('pf-week');
  if(mode==='week'){if(!week||!weeks.includes(week))week=weeks[weeks.length-1]||'';}""",
    """  let week=pfVal('pf-week')||S.pfWeek||'';
  if(mode==='week'){if(!week||!weeks.includes(week))week=weeks[weeks.length-1]||'';S.pfWeek=week;}"""
)
rep(
    '<select id="pf-week" onchange="renderPlan()">',
    '<select id="pf-week" onchange="S.pfWeek=this.value;renderPlan()">'
)

# ---------- 5. Встроенная инструкция: описание презентации ----------
rep(
    '<tr><td><b>Презентация</b></td><td>Собирает <b>.pptx</b> по одному ТУ: титул, краткие итоги и аккуратные слайды по вкладкам. Кнопка активна только при выборе ровно одного ТУ.</td></tr>',
    '<tr><td><b>Презентация</b></td><td>Собирает <b>.pptx</b> по одному ТУ, нескольким выбранным ТУ или всей сети: титул, краткие итоги, сравнение ТУ (при мультивыборе), слайды по вкладкам, план-факт за выбранный месяц и кластеризация.</td></tr>'
)
rep(
    """<li>Кнопка <b>«Презентация»</b> активна только когда выбран <b>ровно один ТУ</b>.</li>
<li>Перед формированием дашборд спросит: настроена ли тонкая кластеризация под территорию? Если нет — предложит оставить общую кластеризацию.</li>
<li>Слайды: титул, краткие итоги, содержание, затем Главная, ГЕ, КОК, Кофе, Пекарня (если заполнена), Кластеризация.</li>
<li>На слайдах: KPI, сравнение недель, графики, рейтинг всех объектов территории (выручка, потери, % потерь), матрицы по дням, сравнение недель.</li>
<li>Тёмная или светлая тема сохраняется на слайдах.</li>
<li>В конце — слайд с контактом вашего ТУ для более детальной информации.</li>
</ul>
<div class="warn">В презентацию не включаются «Требует внимания», «Проверка данных», детализация по товарам и служебные панели настройки. Вкладка «Сеть (УСК)» не включается, так как презентация строится по одному ТУ. Категория без данных (например, пустая «Пекарня») в слайды не попадает.</div>""",
    """<li>Кнопка <b>«Презентация»</b> активна при наличии данных: можно выгрузить отчёт по <b>одному ТУ</b>, по <b>нескольким выбранным ТУ</b> или по <b>всей сети</b>.</li>
<li>Перед формированием дашборд спросит: настроена ли тонкая кластеризация под территорию? Если нет — предложит оставить общую кластеризацию.</li>
<li>Слайды: титул, краткие итоги, содержание, Главная, при нескольких ТУ — <b>Сравнение ТУ (УСК)</b>, категории ГЕ / КОК / Кофе / Пекарня (если заполнены), <b>План-факт</b> за выбранный на вкладке «План-факт» месяц, Кластеризация.</li>
<li>При большом числе объектов слайды адаптируются автоматически: рейтинги показывают топ по выручке и зону внимания по % потерь с метками ТУ, матрицы и сравнения недель сворачиваются в читаемые сводные таблицы по ТУ и дням, «План-факт» выводит сводку по каждому ТУ и полную постраничную таблицу по всем объектам, а «Кластеризация» — сводку по ТУ и объекты с наибольшими нарушениями.</li>
<li>Тёмная или светлая тема сохраняется на слайдах.</li>
<li>В конце — слайд с контактами выбранных ТУ для более детальной информации.</li>
</ul>
<div class="warn">В презентацию не включаются «Требует внимания», «Проверка данных», детализация по товарам и служебные панели настройки. При выборе одного ТУ вкладка «Сеть (УСК)» не включается; при выборе нескольких ТУ (или всех ТУ) добавляется сравнение территорий. Категория без данных (например, пустая «Пекарня») в слайды не попадает.</div>"""
)

# ---------- 5b. Оптимизация renderDetail при сборке мульти-ТУ презентации ----------
rep(
    "let extraHTML='';const w1=document.getElementById('c-w1').value;const w2=document.getElementById('c-w2').value;if(cat==='ГЕ'){extraHTML=`",
    "let extraHTML='';const w1=document.getElementById('c-w1').value;const w2=document.getElementById('c-w2').value;const _po=(typeof window!=='undefined'&&window._pptxRenderOpts)||null;if(!_po||!_po.skipTables){if(cat==='ГЕ'){extraHTML=`"
)
rep(
    "document.getElementById('c-'+px).innerHTML+=(cat==='Кофе'?",
    "}document.getElementById('c-'+px).innerHTML+=(cat==='Кофе'?"
)
rep(
    '<div class="table-card"><h3>Детализация ${cat} <span class="category-badge ${px}">${px.toUpperCase()}</span><button class="btn-export" onclick="exportDetailTableToPNG(\'tbl-${px}\',\'${cat}_Детализация\',\'${px}\')"><i class="fas fa-image"></i> PNG</button></h3>${dPluHTML(data,500,\'tbl-\'+px)}</div>${(cat===\'ГЕ\'||cat===\'КОК\'||cat===\'Пекарня\')&&w1&&w2&&typeof pluCompHTML===\'function\'?pluCompHTML(px,cat,w1,w2):\'\'}`;applyMatrixFit(document.getElementById(\'c-\'+px));renderCharts(px,a);}',
    '${(!_po||!_po.skipDetailTables)?`<div class="table-card"><h3>Детализация ${cat} <span class="category-badge ${px}">${px.toUpperCase()}</span><button class="btn-export" onclick="exportDetailTableToPNG(\'tbl-${px}\',\'${cat}_Детализация\',\'${px}\')"><i class="fas fa-image"></i> PNG</button></h3>${dPluHTML(data,500,\'tbl-\'+px)}</div>${(cat===\'ГЕ\'||cat===\'КОК\'||cat===\'Пекарня\')&&w1&&w2&&typeof pluCompHTML===\'function\'?pluCompHTML(px,cat,w1,w2):\'\'}`:\'\'}`;applyMatrixFit(document.getElementById(\'c-\'+px));renderCharts(px,a);}'
)

# ---------- 6. Версия 3.24.47 ----------
rep("<title>Аналитический Дашборд v3.24.46</title>", "<title>Аналитический Дашборд v3.24.47</title>")
rep(
    '<div class="help-foot">Аналитический Дашборд v3.24.46 · Инструкция встроена в файл и работает без интернета.</div>',
    '<div class="help-foot">Аналитический Дашборд v3.24.47 · Инструкция встроена в файл и работает без интернета.</div>'
)
rep(
    "<title>Инструкция пользователя — Аналитический Дашборд v3.24.46</title>",
    "<title>Инструкция пользователя — Аналитический Дашборд v3.24.47</title>"
)
rep(
    '<div class="badge">Версия 3.24.46 · работает без интернета</div>',
    '<div class="badge">Версия 3.24.47 · работает без интернета</div>'
)
rep(
    '<div class="version-badge" title="v3.24.46 — единый формат имени недели W49-26 во всех режимах: конвертер, БРК-склейка, фильтры, план-факт">v3.24.46</div>',
    '<div class="version-badge" title="v3.24.47 — презентация по нескольким ТУ с адаптацией под большое число объектов; слайд План-факт за выбранный месяц">v3.24.47</div>'
)
rep(
    "wb.Props={Title:'Аналитический Дашборд v3.24.46',Author:'Аналитический Дашборд'};",
    "wb.Props={Title:'Аналитический Дашборд v3.24.47',Author:'Аналитический Дашборд'};"
)
rep(
    "'Проверка данных — Аналитический Дашборд v3.24.46',",
    "'Проверка данных — Аналитический Дашборд v3.24.47',"
)
rep(
    "a.download='дашборд_3.24.46_с_планом_и_категориями.html';",
    "a.download='дашборд_3.24.47_с_планом_и_категориями.html';"
)
rep(
    '<div class="footer">Аналитический Дашборд v3.24.46 · Инструкция пользователя</div>',
    '<div class="footer">Аналитический Дашборд v3.24.47 · Инструкция пользователя</div>'
)

WHATNEW = (
    "<p><b>Что нового в 3.24.47:</b> (1) слайд <b>«План-факт»</b> в презентации теперь всегда строится за тот месяц "
    "(или неделю в недельном режиме), который выбран на вкладке <b>«План-факт»</b>, а не принудительно за последний месяц данных; "
    "(2) добавлена выгрузка презентации PowerPoint при выборе <b>нескольких ТУ</b> (и при «Все ТУ»): появляется раздел «Сеть (УСК)» "
    "со сравнением ТУ, динамикой и лучшими/проблемными объектами, а при большом числе объектов слайды адаптируются автоматически — "
    "рейтинги показывают топ по выручке и зону внимания по % потерь с метками ТУ, матрицы и сравнения недель строятся в виде читаемых "
    "нативных таблиц по ТУ и дням/неделям (без гигантских скриншотов), «План-факт» выводит сводку по каждому ТУ и полную постраничную "
    "детализацию по всем объектам без обрезки, а «Кластеризация» — сводку по ТУ и проблемные объекты с наибольшими нарушениями.</p>\n"
)
rep("<p><b>Что нового в 3.24.46:</b>", WHATNEW + "<p><b>Что нового в 3.24.46:</b>")

open(DST, 'w', encoding='utf-8').write(h)
print('OK', DST, orig, '->', len(h))
