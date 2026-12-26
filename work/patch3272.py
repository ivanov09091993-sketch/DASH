# -*- coding: utf-8 -*-
# 3.24.31 -> 3.24.32 :
# 1) в сравнении недель по ПОТЕРЯМ значок плана теперь про план СПИСАНИЙ (норма %, плавающий бюджет, превышение);
#    в выручке — как раньше про план выручки; оба значка учитывают чекбоксы дней;
# 2) в Пекарне добавлен блок сравнения недель по ШТУКАМ (metric 'qty'), только в Пекарне.
SRC='3.24.31.html'; DST='3.24.32.html'
h=open(SRC,encoding='utf-8').read()
orig=len(h)
def rep(old,new):
    global h
    assert h.count(old)==1,(h.count(old),old[:70])
    h=h.replace(old,new)

# 1) planChip: учитываем дни сравнения (факт и пропорция плана)
rep("const scale=planScale(month,week);\n  const planRev=p.rev*scale;",
"const allDaysC=!S.compDays||S.compDays.every(Boolean);\n  const scale=allDaysC?planScale(month,week):(S.compDays.filter(Boolean).length/daysInMonthOf(month));\n  const planRev=p.rev*scale;")
rep("let fact=0;S.sales.forEach(r=>{if(String(r.Week)===String(week)&&r.Store===store&&r.Category===cat)fact+=(+r.Revenue||0);});",
"const dayOkC=r=>{if(!S.compDays)return true;if(!r.Date)return false;return !!S.compDays[(new Date(r.Date).getDay()+6)%7];};let fact=0;S.sales.forEach(r=>{if(String(r.Week)===String(week)&&r.Store===store&&r.Category===cat&&dayOkC(r))fact+=(+r.Revenue||0);});")

# 2) planChipLoss — значок плана списаний
rep("выполн. <b>${ach.toFixed(0)}%</b></span>`;\n}",
"""выполн. <b>${ach.toFixed(0)}%</b></span>`;
}
function planChipLoss(store,cat,week){
  if(cat!=='КОК'&&cat!=='Пекарня')return '';
  const month=monthOfWeek(week);
  const p=planGroup(month,store,cat);
  if(!p.has||!(+p.pct))return '';
  const dayOkC=r=>{if(!S.compDays)return true;if(!r.Date)return false;return !!S.compDays[(new Date(r.Date).getDay()+6)%7];};
  let rev=0,loss=0;S.sales.forEach(r=>{if(String(r.Week)===String(week)&&r.Store===store&&r.Category===cat&&dayOkC(r)){rev+=(+r.Revenue||0);loss+=(+r.LossRub||0);}});
  const allow=rev*(+p.pct)/100;
  if(allow<=0&&loss<=0)return '';
  const over=loss-allow;
  const cls=over<=0?'pos':'neg';
  const pctFact=rev>0?loss/rev*100:0;
  return `<span class="sc-plan ${cls}" title="Норма списаний ${(+p.pct).toFixed(2)}% из плана · бюджет = выручка недели (по отмеченным дням) × норма · факт потерь ${fM(loss)} (${pctFact.toFixed(2)}%)">📉 норма ${(+p.pct).toFixed(2)}% · бюджет ${fM(allow)} · ${over<=0?'в норме':'превышение'} <b>${over<=0?'−':'+'}${fM(Math.abs(over))}</b></span>`;
}""")

# 3) в блоке потерь — значок плана списаний, в выручке — плана выручки, в штуках — без значка
rep("<div class=\"sc-day sc-plan-cell\">${planChip(store,cat,w2)}</div>",
"<div class=\"sc-day sc-plan-cell\">${metric==='loss'?planChipLoss(store,cat,w2):(metric==='revenue'?planChip(store,cat,w2):'')}</div>")

# 4) metric 'qty': форматирование чисел, единица «штук»
rep("const fmtValue = (metric === 'cups') ? fN : fM;",
"const fmtValue = (metric === 'cups'||metric === 'qty') ? fN : fM;")
rep("const formatted = (metric === 'cups') ? fN(Math.abs(diff)) : fM(Math.abs(diff));",
"const formatted = (metric === 'cups'||metric === 'qty') ? fN(Math.abs(diff)) : fM(Math.abs(diff));")
rep("const v1Display = (metric === 'cups') ? fN(v1) : fM(v1);const v2Display = (metric === 'cups') ? fN(v2) : fM(v2);",
"const v1Display = (metric === 'cups'||metric === 'qty') ? fN(v1) : fM(v1);const v2Display = (metric === 'cups'||metric === 'qty') ? fN(v2) : fM(v2);")
rep("const unitSymbol = metric === 'cups' ? 'чашек' : unitLabel;",
"const unitSymbol = metric === 'cups' ? 'чашек' : (metric === 'qty' ? 'штук' : unitLabel);")

# 5) блок сравнения по штукам — только в Пекарне
rep("${weekComparisonHTML('Пекарня',w1,w2,'loss','потери','bakery')}",
"${weekComparisonHTML('Пекарня',w1,w2,'loss','потери','bakery')}${weekComparisonHTML('Пекарня',w1,w2,'qty','штукам','bakery')}")

# bump
vers=['3.24.31','3.24.30','3.24.29','3.24.28','3.24.27','3.24.26','3.24.25','3.24.24','3.24.23','3.24.22','3.24.21','3.24.20','3.24.19','3.24.18','3.24.17','3.24.16','3.24.15','3.24.14','3.24.13','3.24.12','3.24.11','3.24.10','3.24.8','3.24.7','3.24.6','3.24.5','3.24.4','3.24.3']
for v in vers: h=h.replace('<h4>v'+v+'</h4>','@@H'+v.replace('.','')+'@@')
h=h.replace('3.24.31','3.24.32')
for v in vers: h=h.replace('@@H'+v.replace('.','')+'@@','<h4>v'+v+'</h4>')
open(DST,'w',encoding='utf-8').write(h)
print('OK',DST,orig,'->',len(h))
