
<script>
/* ===== v3.24.28: «Сравнение по PLU» — сворачиваемый блок под детализацией ГЕ / КОК / Пекарня.
   Статусы: сопоставимые (в обеих), новинки (только B), выведенные (только A). Нулевые = нет продаж (выручка и ШТ = 0) в обеих неделях. ===== */
S.pluC={};
function pluSt(px){
  var st=S.pluC[px];
  if(!st){
    var openRaw=safeGet('pluCompOpen_'+px),zeroRaw=safeGet('pluZero_'+px);
    if(px==='bakery'){if(openRaw===null)openRaw=safeGet('bakeryPluCompOpen');if(zeroRaw===null)zeroRaw=safeGet('bakeryPluZero');}
    st=S.pluC[px]={open:openRaw!=='0',zero:zeroRaw!=='0',filter:'all',search:'',sort:{key:'dRev',dir:'desc'},rows:[],weeks:['','']};
  }
  return st;
}
function pluNum(v,d){return (v||0).toLocaleString('ru-RU',{minimumFractionDigits:0,maximumFractionDigits:d==null?1:d});}
function pluSigned(v,fmt){if(Math.abs(v)<1e-9)return '<span style="color:#9ca3af">0</span>';return '<span style="color:'+(v>0?'#10b981':'#ef4444')+';font-weight:600;white-space:nowrap">'+(v>0?'+':'−')+fmt(Math.abs(v))+'</span>';}
function pluDriver(n,o,b){var an=Math.abs(n),ao=Math.abs(o),ab=Math.abs(b),m=Math.max(an,ao,ab);if(m<1e-9)return '';return m===an?'новинки':(m===ao?'выведенные':'сопоставимые PLU');}
function pluDelta(v,fmt,goodUp){
  if(v==null)return '<span style="color:#6b7280">—</span>';
  var zero=Math.abs(v)<1e-9,up=v>0;
  var col=zero?'#9ca3af':((up===goodUp)?'#10b981':'#ef4444');
  return '<span style="color:'+col+';font-weight:600;white-space:nowrap">'+(zero?'':(up?'▲ +':'▼ −'))+fmt(Math.abs(v))+'</span>';
}
function pluBadge(st){
  if(st==='new')return '<span class="plu-badge" title="Есть только в неделе B" style="color:#10b981;border-color:rgba(16,185,129,.4)">🆕 новинка</span>';
  if(st==='out')return '<span class="plu-badge" title="Есть только в неделе A" style="color:#ef4444;border-color:rgba(239,68,68,.4)">⛔ выведен</span>';
  return '<span class="plu-badge" title="Есть в обеих неделях" style="color:#9ca3af;border-color:rgba(156,163,175,.35)">↔ сопоставимые</span>';
}
function pluMoveCol(title,fmt,n,o,b,tot){
  var v=tot>1e-9?['положительная динамика','#10b981']:(tot<-1e-9?['отрицательная динамика','#ef4444']:['без изменений','#9ca3af']);
  return '<div><h4>'+title+'</h4><table>'
    +'<tr><td>🆕 Новинки (только B)</td><td class="num">'+pluSigned(n,fmt)+'</td></tr>'
    +'<tr><td>⛔ Выведенные (только A)</td><td class="num">'+pluSigned(o,fmt)+'</td></tr>'
    +'<tr><td>↔ Сопоставимые</td><td class="num">'+pluSigned(b,fmt)+'</td></tr>'
    +'<tr style="font-weight:700"><td style="border-top:2px solid rgba(128,128,128,.3)">Итого Δ</td><td class="num" style="border-top:2px solid rgba(128,128,128,.3)">'+pluSigned(tot,fmt)+'</td></tr>'
    +'<tr><td colspan="2" style="padding-top:6px"><span class="plu-badge" style="color:'+v[1]+';border-color:'+v[1]+'">'+v[0]+'</span></td></tr>'
    +'</table></div>';
}
function pluTh(px,key,label,extra){
  return '<th class="num" onclick="sortPlu(\''+px+'\',\''+key+'\')" title="Сортировать" '+(extra||'')+'>'+label+dArrow(pluSt(px).sort,key)+'</th>';
}
function pluTableHTML(px){
  var st=pluSt(px);
  var rows=st.rows.slice();
  var q=(st.search||'').toLowerCase().trim();
  if(st.filter!=='all')rows=rows.filter(function(r){return r.status===st.filter;});
  if(q)rows=rows.filter(function(r){return String(r.name).toLowerCase().indexOf(q)>=0||String(r.id).toLowerCase().indexOf(q)>=0;});
  rows.sort(dCmp(st.sort,'dRev'));
  var t=rows.reduce(function(a,r){a.ar+=r.aRev;a.br+=r.bRev;a.as+=r.aSk;a.bs+=r.bSk;a.al+=r.aLr;a.bl+=r.bLr;return a;},{ar:0,br:0,as:0,bs:0,al:0,bl:0});
  var alp=t.ar>0?t.al/t.ar*100:0,blp=t.br>0?t.bl/t.br*100:0;
  var h='<table class="plu-table" id="tbl-plu-'+px+'"><thead><tr>'
    +'<th rowspan="2" onclick="sortPlu(\''+px+'\',\'name\')" style="text-align:left;cursor:pointer">PLU'+dArrow(st.sort,'name')+'</th>'
    +'<th rowspan="2" onclick="sortPlu(\''+px+'\',\'status\')" style="cursor:pointer">Статус'+dArrow(st.sort,'status')+'</th>'
    +'<th colspan="4" class="grp">Выручка</th><th colspan="3" class="grp">ШТ</th><th colspan="2" class="grp">Потери ₽</th><th colspan="3" class="grp">Потери, %</th>'
    +'<th rowspan="2" onclick="sortPlu(\''+px+'\',\'aNst\')" style="cursor:pointer">Объекты A→B'+dArrow(st.sort,'aNst')+'</th></tr><tr>'
    +pluTh(px,'aRev','A')+pluTh(px,'bRev','B')+pluTh(px,'dRev','Δ ₽')+pluTh(px,'dRevPct','Δ %')
    +pluTh(px,'aSk','A')+pluTh(px,'bSk','B')+pluTh(px,'dSk','Δ')
    +pluTh(px,'aLr','A')+pluTh(px,'bLr','B')
    +pluTh(px,'aLp','A')+pluTh(px,'bLp','B')+pluTh(px,'dLp','Δ п.п.')+'</tr></thead><tbody>';
  if(!rows.length)h+='<tr><td colspan="15" style="text-align:center;color:#6b7280;padding:14px">Ничего не найдено — измените фильтр или поиск</td></tr>';
  rows.forEach(function(r){
    var cls=r.status==='out'?' class="plu-out"':(r.status==='new'?' class="plu-new"':'');
    var ncol=r.bNst>r.aNst?'#10b981':(r.bNst<r.aNst?'#ef4444':'#9ca3af');
    h+='<tr'+cls+' data-status="'+r.status+'"><td style="text-align:left"><b>'+esc(r.name)+'</b> <span style="color:#6b7280;font-size:11px">'+esc(String(r.id))+'</span></td>'
      +'<td>'+pluBadge(r.status)+'</td>'
      +'<td class="num">'+fM(r.aRev)+'</td><td class="num">'+fM(r.bRev)+'</td>'
      +'<td class="num">'+pluDelta(r.dRev,fM,true)+'</td>'
      +'<td class="num">'+(r.dRevPct==null?'<span style="color:#6b7280">—</span>':pluDelta(r.dRevPct,function(v){return v.toFixed(1)+'%';},true))+'</td>'
      +'<td class="num">'+pluNum(r.aSk)+'</td><td class="num">'+pluNum(r.bSk)+'</td>'
      +'<td class="num">'+pluDelta(r.dSk,function(v){return pluNum(v);},true)+'</td>'
      +'<td class="num">'+fM(r.aLr)+'</td><td class="num">'+fM(r.bLr)+'</td>'
      +'<td class="num">'+r.aLp.toFixed(2)+'</td><td class="num">'+r.bLp.toFixed(2)+'</td>'
      +'<td class="num">'+pluDelta(r.dLp,function(v){return v.toFixed(2);},false)+'</td>'
      +'<td class="num" style="color:'+ncol+';font-weight:600">'+r.aNst+' → '+r.bNst+'</td></tr>';
  });
  h+='<tr style="font-weight:700;border-top:2px solid rgba(128,128,128,.35)"><td style="text-align:left">Итого ('+rows.length+' PLU)</td><td></td>'
    +'<td class="num">'+fM(t.ar)+'</td><td class="num">'+fM(t.br)+'</td>'
    +'<td class="num">'+pluDelta(t.br-t.ar,fM,true)+'</td>'
    +'<td class="num">'+(t.ar>0?pluDelta((t.br-t.ar)/t.ar*100,function(v){return v.toFixed(1)+'%';},true):'—')+'</td>'
    +'<td class="num">'+pluNum(t.as)+'</td><td class="num">'+pluNum(t.bs)+'</td>'
    +'<td class="num">'+pluDelta(t.bs-t.as,function(v){return pluNum(v);},true)+'</td>'
    +'<td class="num">'+fM(t.al)+'</td><td class="num">'+fM(t.bl)+'</td>'
    +'<td class="num">'+alp.toFixed(2)+'</td><td class="num">'+blp.toFixed(2)+'</td>'
    +'<td class="num">'+pluDelta(blp-alp,function(v){return v.toFixed(2);},false)+'</td><td></td></tr>';
  h+='</tbody></table>';
  return h;
}
function pluCompHTML(px,cat,w1,w2){
  var st=pluSt(px);
  var base=getFilteredForComparison(cat);
  var A=aggPlu(base.filter(function(r){return String(r.Week)===String(w1);}));
  var B=aggPlu(base.filter(function(r){return String(r.Week)===String(w2);}));
  var ma={},mb={};A.forEach(function(p){ma[p.key]=p;});B.forEach(function(p){mb[p.key]=p;});
  var keys=Object.keys(ma);Object.keys(mb).forEach(function(k){if(!ma[k])keys.push(k);});
  var rows=keys.map(function(k){
    var a=ma[k]||null,b=mb[k]||null,ref=a||b;
    var ar=a?a.rev:0,br=b?b.rev:0;
    return {key:k,id:ref.id,name:ref.name,status:(a&&b)?'both':(b?'new':'out'),
      aRev:ar,bRev:br,dRev:br-ar,dRevPct:ar>0?(br-ar)/ar*100:null,
      aSk:a?a.sk:0,bSk:b?b.sk:0,dSk:(b?b.sk:0)-(a?a.sk:0),
      aLr:a?a.lr:0,bLr:b?b.lr:0,aLp:a?a.lp:0,bLp:b?b.lp:0,dLp:(b?b.lp:0)-(a?a.lp:0),
      aNst:a?a.nst:0,bNst:b?b.nst:0,zero:(ar===0&&br===0&&(a?a.sk:0)===0&&(b?b.sk:0)===0)};
  });
  if(!st.zero)rows=rows.filter(function(r){return !r.zero;});
  st.rows=rows;st.weeks=[w1,w2];
  var countA=rows.filter(function(r){return r.status!=='new';}).length,countB=rows.filter(function(r){return r.status!=='out';}).length;
  var nBoth=0,nNew=0,nOut=0,newRev=0,outRev=0,totA=0,totB=0;
  var newSk=0,outSk=0,bothDRev=0,bothDSk=0,totSkA=0,totSkB=0;
  rows.forEach(function(r){totA+=r.aRev;totB+=r.bRev;totSkA+=r.aSk;totSkB+=r.bSk;
    if(r.status==='both'){nBoth++;bothDRev+=r.dRev;bothDSk+=r.dSk;}
    else if(r.status==='new'){nNew++;newRev+=r.bRev;newSk+=r.bSk;}
    else{nOut++;outRev+=r.aRev;outSk+=r.aSk;}});
  var dTotRev=totB-totA,dTotSk=totSkB-totSkA;
  var sgn=function(v,fmt){return (v>=0?'+':'−')+fmt(Math.abs(v));};
  var phrase=function(d){return d>1e-9?'положительная динамика':(d<-1e-9?'отрицательная динамика':'без изменений');};
  var dr=pluDriver(newRev,-outRev,bothDRev),ds=pluDriver(newSk,-outSk,bothDSk);
  var stab=rows.length?nBoth/rows.length*100:0;
  var insight='Ассортимент стабилен на <b>'+stab.toFixed(0)+'%</b>: '+nBoth+' сопоставимых PLU, '+nNew+' новинок (только B), '+nOut+' выведенных (только A).';
  if(nOut)insight+=' Выручка выведенных PLU в неделе A — <b style="color:#ef4444">'+fM(outRev)+'</b> ('+(totA>0?(outRev/totA*100).toFixed(1):'0')+'% выручки недели A).';
  if(nNew)insight+=' Новинки дали <b style="color:#10b981">'+fM(newRev)+'</b> в неделе B.';
  var moveTxt='В ШТ: новинки +'+pluNum(newSk)+', выведенные −'+pluNum(outSk)+', сопоставимые '+sgn(bothDSk,pluNum)+' — '+phrase(dTotSk)+' ('+sgn(dTotSk,pluNum)+' ШТ)'+(ds?', основной вклад — '+ds:'')+'. '
    +'В деньгах: новинки +'+fM(newRev)+', выведенные −'+fM(outRev)+', сопоставимые '+sgn(bothDRev,fM)+' — '+phrase(dTotRev)+' ('+sgn(dTotRev,fM)+')'+(dr?', основной вклад — '+dr:'')+'.';
  var moveHTML='<div class="plu-move"><div class="plu-note" style="margin:0 0 8px"><b>📈 Движение ассортимента · неделя A → B</b> — из чего сложился общий прирост: новинки (только B), выведенные (только A) и динамика сопоставимых PLU.</div>'
    +'<div class="plu-move-grid">'+pluMoveCol('В деньгах, ₽',fM,newRev,-outRev,bothDRev,dTotRev)+pluMoveCol('В штуках, ШТ',function(v){return pluNum(v);},newSk,-outSk,bothDSk,dTotSk)+'</div>'
    +'<div class="plu-note">'+moveTxt+'</div></div>';
  var open=st.open;
  var h='<style id="plu-style-'+px+'">'
    +'.plu-head{display:flex;align-items:center;gap:10px;cursor:pointer;user-select:none}'
    +'.plu-head h3{margin:0;flex:1}'
    +'.plu-chev{transition:transform .2s;color:#9ca3af}'
    +'.plu-kpis{display:flex;gap:10px;flex-wrap:wrap;margin:12px 0}'
    +'.plu-kpi{border:1px solid rgba(128,128,128,.25);border-radius:8px;padding:8px 12px;font-size:12px;color:#9ca3af}'
    +'.plu-kpi b{display:block;font-size:15px;color:inherit}'
    +'.plu-chips{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0;align-items:center}'
    +'.plu-chip{background:transparent;border:1px solid #374151;color:#9ca3af;border-radius:16px;padding:4px 12px;font-size:12px;cursor:pointer}'
    +'.plu-chip.active{border-color:#667EEA;color:#667EEA;background:rgba(102,126,234,.12)}'
    +'body:not(.dark) .plu-chip{border-color:#d1d5db;color:#6b7280}'
    +'.plu-search{background:#111827;color:#e5e7eb;border:1px solid #374151;border-radius:6px;padding:4px 8px;font-size:12px;min-width:180px;margin-left:auto}'
    +'body:not(.dark) .plu-search{background:#fff;color:#111827;border-color:#d1d5db}'
    +'.plu-table{width:100%;border-collapse:collapse;font-size:12px}'
    +'.plu-table th{padding:6px 8px;font-size:11px;color:#9ca3af;border-bottom:1px solid rgba(128,128,128,.25);white-space:nowrap;text-align:right}'
    +'.plu-table th.grp{text-align:center;color:#667EEA;border-left:1px solid rgba(128,128,128,.2)}'
    +'.plu-table td{padding:6px 8px;border-top:1px solid rgba(128,128,128,.12);white-space:nowrap}'
    +'.plu-table td.num{text-align:right}'
    +'.plu-table tbody tr:hover{background:rgba(102,126,234,.06)}'
    +'tr.plu-out{background:rgba(239,68,68,.07)}'
    +'tr.plu-new{background:rgba(16,185,129,.07)}'
    +'.plu-badge{border:1px solid;border-radius:10px;padding:2px 8px;font-size:11px;white-space:nowrap}'
    +'.plu-note{font-size:12px;color:#9ca3af;margin:8px 0;line-height:1.6}'
    +'.plu-move{margin:12px 0;border:1px solid rgba(128,128,128,.2);border-radius:8px;padding:10px 12px}'
    +'.plu-move-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}'
    +'@media(max-width:900px){.plu-move-grid{grid-template-columns:1fr}}'
    +'.plu-move h4{margin:0 0 6px;font-size:12px;color:#9ca3af;font-weight:600}'
    +'.plu-move table{width:100%;border-collapse:collapse;font-size:12px}'
    +'.plu-move td{padding:4px 6px;border-top:1px solid rgba(128,128,128,.12)}'
    +'.plu-move td.num{text-align:right}'
    +'.plu-zero{display:flex;align-items:center;gap:6px;font-size:12px;color:#9ca3af;cursor:pointer;user-select:none;white-space:nowrap}'
    +'.plu-zero input{accent-color:#667EEA;cursor:pointer}'
    +'</style>';
  h+='<div class="table-card plu-card" id="plu-card-'+px+'" style="margin-top:16px">'
    +'<div class="plu-head" onclick="togglePlu(\''+px+'\')"><h3>🔍 Сравнение по PLU · '+cat+' <span class="category-badge '+px+'">'+px.toUpperCase()+'</span></h3>'
    +'<button class="btn-export" onclick="event.stopPropagation();exportDetailTableToPNG(\'tbl-plu-'+px+'\',\''+cat+'_Сравнение_PLU\',\''+px+'\')"><i class="fas fa-image"></i> PNG</button>'
    +'<i class="fas fa-chevron-down plu-chev" id="plu-chev-'+px+'" style="'+(open?'':'transform:rotate(-90deg)')+'"></i></div>'
    +'<div id="plu-body-'+px+'" style="'+(open?'':'display:none')+'">'
    +'<div class="plu-note">Неделя A: <b>'+esc(weekLabel(w1))+'</b> · Неделя B: <b>'+esc(weekLabel(w2))+'</b>. Сравнение не зависит от недели/периода анализа сверху. ↔ сопоставимые — есть в обеих неделях; 🆕 новинки — есть только в B; ⛔ выведенные — есть только в A (вывели из ассортимента).</div>'
    +'<div class="plu-kpis">'
    +'<div class="plu-kpi">PLU в неделе A<b>'+countA+'</b></div>'
    +'<div class="plu-kpi">PLU в неделе B<b>'+countB+'</b></div>'
    +'<div class="plu-kpi" title="Есть в обеих неделях">Сопоставимые<b>'+nBoth+'</b></div>'
    +'<div class="plu-kpi">↔ Сопоставимые: динамика<b>'+pluSigned(bothDRev,fM)+' · '+pluSigned(bothDSk,function(v){return pluNum(v);})+' ШТ</b></div>'
    +'<div class="plu-kpi" style="color:#10b981" title="Есть только в неделе B">🆕 Новинки (только B)<b>'+nNew+' · '+fM(newRev)+'</b></div>'
    +'<div class="plu-kpi" style="color:#ef4444" title="Есть только в неделе A">⛔ Выведенные (только A)<b>'+nOut+' · '+fM(outRev)+'</b></div>'
    +'<div class="plu-kpi">Стабильность ассортимента<b>'+stab.toFixed(0)+'%</b></div>'
    +'</div>'
    +'<div class="plu-note">'+insight+'</div>'
    +moveHTML
    +'<div class="plu-chips">'
    +'<button class="plu-chip'+(st.filter==='all'?' active':'')+'" data-f="all" onclick="setPluFilter(\''+px+'\',\'all\')">Все ('+rows.length+')</button>'
    +'<button class="plu-chip'+(st.filter==='both'?' active':'')+'" data-f="both" title="Есть в обеих неделях" onclick="setPluFilter(\''+px+'\',\'both\')">Сопоставимые ('+nBoth+')</button>'
    +'<button class="plu-chip'+(st.filter==='new'?' active':'')+'" data-f="new" title="Есть только в неделе B" onclick="setPluFilter(\''+px+'\',\'new\')">🆕 Новинки · только B ('+nNew+')</button>'
    +'<button class="plu-chip'+(st.filter==='out'?' active':'')+'" data-f="out" title="Есть только в неделе A" onclick="setPluFilter(\''+px+'\',\'out\')">⛔ Выведенные · только A ('+nOut+')</button>'
    +'<label class="plu-zero" title="Нулевые = PLU без продаж в обеих неделях (выручка и ШТ = 0), включая позиции только со списаниями. Снимите галочку — всё пересчитается без них."><input type="checkbox" id="plu-zero-'+px+'" '+(st.zero?'checked':'')+' onchange="setPluZero(\''+px+'\',this.checked)"> учитывать нулевые</label>'
    +'<input class="plu-search" placeholder="Поиск по названию или ID…" value="'+esc(st.search||'')+'" oninput="pluSt(\''+px+'\').search=this.value;refreshPlu(\''+px+'\')">'
    +'</div>'
    +'<div class="table-wrap" id="plu-table-wrap-'+px+'">'+pluTableHTML(px)+'</div>'
    +'</div></div>';
  return h;
}
function refreshPlu(px){
  var wrap=document.getElementById('plu-table-wrap-'+px);if(!wrap)return;
  wrap.innerHTML=pluTableHTML(px);
  var card=document.getElementById('plu-card-'+px);if(!card)return;
  card.querySelectorAll('.plu-chip').forEach(function(ch){ch.classList.toggle('active',ch.getAttribute('data-f')===pluSt(px).filter);});
}
function setPluFilter(px,f){pluSt(px).filter=f;refreshPlu(px);}
function sortPlu(px,key){var st=pluSt(px),s=st.sort||{key:'dRev',dir:'desc'};st.sort={key:key,dir:s.key===key&&s.dir==='desc'?'asc':'desc'};refreshPlu(px);}
function togglePlu(px){
  var st=pluSt(px);st.open=!st.open;safeSet('pluCompOpen_'+px,st.open?'1':'0');
  var b=document.getElementById('plu-body-'+px);if(b)b.style.display=st.open?'':'none';
  var c=document.getElementById('plu-chev-'+px);if(c)c.style.transform=st.open?'':'rotate(-90deg)';
}
function setPluZero(px,v){
  var st=pluSt(px);st.zero=!!v;safeSet('pluZero_'+px,st.zero?'1':'0');
  var el=document.getElementById('plu-card-'+px);
  if(el&&st.weeks[0]&&st.weeks[1]){
    var old=document.getElementById('plu-style-'+px);if(old)old.remove();
    var cat=px==='bakery'?'Пекарня':(px==='ge'?'ГЕ':'КОК');
    el.outerHTML=pluCompHTML(px,cat,st.weeks[0],st.weeks[1]);
  }else if(typeof upd==='function')upd();
}
</script>
