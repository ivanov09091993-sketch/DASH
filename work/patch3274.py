# -*- coding: utf-8 -*-
# 3.24.34 -> 3.24.35 : презентация —
# 1) содержание «повеселее»: иконки, цветные номера, короткие подписи;
# 2) Главная: на слайде KPI остаются динамика по дням + бублик (крупно), топ-10 выручки/списаний — отдельным слайдом;
# 3) ГЕ/КОК/Кофе/Пекарня: на слайде KPI только динамика (на всю ширину), топ-10 — отдельным слайдом.
SRC='3.24.34.html'; DST='3.24.35.html'
h=open(SRC,encoding='utf-8').read()
orig=len(h)
def rep(old,new):
    global h
    assert h.count(old)==1,(h.count(old),old[:80])
    h=h.replace(old,new)

# 1) содержание
rep("s=newSlide('Содержание');\n  tocList.forEach((t,i)=>{const y=1.2+i*0.72;s.addShape(pptx.ShapeType.ellipse,{x:0.7,y,w:0.42,h:0.42,fill:{color:'667EEA'},line:{color:'667EEA'}});pptxText(s,String(i+1),0.7,y+0.06,0.42,0.3,{fontSize:14,bold:true,color:'FFFFFF',align:'center'});pptxText(s,t.name,1.35,y+0.04,11.0,0.4,{fontSize:16,color:C.textColor});});",
"""s=newSlide('📋 Содержание отчёта');
  const tocIcon={main:'🏠',network:'🌐',ge:'🍱',kok:'🍕',coffee:'☕',bakery:'🥐',cluster:'🧩'};
  const tocDesc={main:'выручка, потери, динамика по дням и топы',network:'свод по территории, ТУ и городам',ge:'готовая еда: динамика, топы, объекты',kok:'кулинария: динамика, топы, объекты',coffee:'кофе: чашки, динамика, топы',bakery:'пекарня: динамика, топы, сравнение по штукам',cluster:'ассортиментные кластеры по объектам'};
  const tocCol=['667EEA','10B981','F59E0B','EF4444','8B5CF6','0EA5E9','EC4899','14B8A6'];
  tocList.forEach((t,i)=>{const y=1.05+i*0.74;const col=tocCol[i%tocCol.length];const icon=t.id?(tocIcon[t.id]||'📄'):(t.name==='План-факт'?'🎯':'');const desc=t.id?(tocDesc[t.id]||''):(t.name==='План-факт'?'план, факт, прогноз и норма списаний':'');
    s.addShape(pptx.ShapeType.ellipse,{x:0.7,y:y+0.05,w:0.44,h:0.44,fill:{color:col},line:{color:col}});
    pptxText(s,String(i+1),0.7,y+0.11,0.44,0.3,{fontSize:14,bold:true,color:'FFFFFF',align:'center'});
    pptxText(s,icon+'  '+t.name,1.35,y,11.0,0.36,{fontSize:16,bold:true,color:C.textColor});
    if(desc)pptxText(s,desc,1.62,y+0.36,10.7,0.26,{fontSize:10,color:C.muted});
    s.addShape(pptx.ShapeType.rect,{x:1.35,y:y+0.66,w:11.3,h:0.012,fill:{color:C.cardLine},line:{color:C.cardLine}});
  });""")

# 2) Главная: динамика + бублик крупно, топы — отдельный слайд
rep("        const ch=(7.05-cy-0.1)/2;\n        placeImg(sl,cap.canvas,R.charts['main-cd'],{x:0.4,y:cy,w:6.16,h:ch});\n        placeImg(sl,cap.canvas,R.charts['main-cs'],{x:6.77,y:cy,w:6.16,h:ch});\n        placeImg(sl,cap.canvas,R.charts['main-ctr'],{x:0.4,y:cy+ch+0.1,w:6.16,h:ch});\n        placeImg(sl,cap.canvas,R.charts['main-ctl'],{x:6.77,y:cy+ch+0.1,w:6.16,h:ch});\n        footer(sl);",
"""        const ch=7.05-cy-0.1;
        placeImg(sl,cap.canvas,R.charts['main-cd'],{x:0.4,y:cy,w:6.16,h:ch});
        placeImg(sl,cap.canvas,R.charts['main-cs'],{x:6.77,y:cy,w:6.16,h:ch});
        footer(sl);
        if(R.charts['main-ctr']||R.charts['main-ctl']){
          const sl2=newSlide('Главная — топ-10 по выручке и списаниям');
          placeImg(sl2,cap.canvas,R.charts['main-ctr'],{x:0.4,y:0.95,w:6.16,h:6.0});
          placeImg(sl2,cap.canvas,R.charts['main-ctl'],{x:6.77,y:0.95,w:6.16,h:6.0});
          footer(sl2);
        }""")

# 3) категории: динамика на всю ширину, топы — отдельный слайд
rep("        placeImg(sl,cap.canvas,R.charts[px+'-cd'],{x:0.4,y:2.0,w:4.11,h:4.95});\n        placeImg(sl,cap.canvas,R.charts[px+'-ctr'],{x:4.61,y:2.0,w:4.11,h:4.95});\n        placeImg(sl,cap.canvas,R.charts[px+'-ctl'],{x:8.82,y:2.0,w:4.11,h:4.95});\n        footer(sl);",
"""        placeImg(sl,cap.canvas,R.charts[px+'-cd'],{x:0.4,y:2.0,w:12.53,h:4.95});
        footer(sl);
        if(R.charts[px+'-ctr']||R.charts[px+'-ctl']){
          const sl2=newSlide(tab.name+' — топ-10 по выручке и списаниям');
          placeImg(sl2,cap.canvas,R.charts[px+'-ctr'],{x:0.4,y:0.95,w:6.16,h:6.0});
          placeImg(sl2,cap.canvas,R.charts[px+'-ctl'],{x:6.77,y:0.95,w:6.16,h:6.0});
          footer(sl2);
        }""")

# bump
vers=['3.24.34','3.24.33','3.24.32','3.24.31','3.24.30','3.24.29','3.24.28','3.24.27','3.24.26','3.24.25','3.24.24','3.24.23','3.24.22','3.24.21','3.24.20','3.24.19','3.24.18','3.24.17','3.24.16','3.24.15','3.24.14','3.24.13','3.24.12','3.24.11','3.24.10','3.24.8','3.24.7','3.24.6','3.24.5','3.24.4','3.24.3']
for v in vers: h=h.replace('<h4>v'+v+'</h4>','@@H'+v.replace('.','')+'@@')
h=h.replace('3.24.34','3.24.35')
for v in vers: h=h.replace('@@H'+v.replace('.','')+'@@','<h4>v'+v+'</h4>')
open(DST,'w',encoding='utf-8').write(h)
print('OK',DST,orig,'->',len(h))
