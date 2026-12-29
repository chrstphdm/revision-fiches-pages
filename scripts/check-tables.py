#!/usr/bin/env python3
"""Parcours réel dans Chrome sur les exports autonomes des multiplications."""
from pathlib import Path
import os, shutil, tempfile, subprocess

ROOT=Path(__file__).resolve().parents[1]
PAGE=ROOT/'docs/fiches/ce2/mathematiques/tables-de-multiplication.html'
CHROME=os.getenv('CHROME') or shutil.which('google-chrome') or shutil.which('chromium')
if not CHROME:
    raise SystemExit('Chrome indisponible')
TEST=r"""
<script>
try {
 const a=(ok,msg)=>{if(!ok)throw Error(msg)};
 const click=sel=>{const el=document.querySelector(sel);a(el&&!el.disabled,'Contrôle absent ou désactivé '+sel);el.click()};
 const fit=()=>a(document.documentElement.scrollWidth<=innerWidth+1,'Débordement horizontal');
 const size=n=>{const e=document.querySelector('#length');a([...e.options].some(o=>Number(o.value)===n),'Taille proposée '+n);e.value=String(n);e.dispatchEvent(new Event('change',{bubbles:true}))};
 const digits=n=>{for(const digit of String(n))click('[data-digit="'+digit+'"]');click('#submitAnswer')};
 const read=()=>{const text=document.querySelector('.answer-row')?.textContent;const m=text?.match(/(\d+)\s*×\s*(\d+)\s*=\s*\?/);a(m,'Produit attendu '+text);return [+m[1],+m[2]]};
 let t=Date.now();Date.now=()=>t;
 a(Tables.facts([2,3,5]).length===27,'27 produits uniques hors zéro');
 const plan=Tables.trainingPlan(Tables.defaults(),[2,3,5],12,t,()=>.5);
 a(new Set(plan.map(f=>f.key)).size===12,'12 produits distincts');
 a(new Set(plan.map(f=>f.table)).size===3,'Toutes les tables représentées');
 a(plan.every(f=>f.a>0&&f.b>0),'Aucun facteur zéro');
 a(plan.filter(f=>[6,7,8,9].includes(f.a)||[6,7,8,9].includes(f.b)).length>=6,'Priorité aux produits difficiles');
 click('[data-mode="train"]');fit();
 click('#tables [data-table="2"]');size(27);click('[data-action="start"]');
 a(!document.querySelector('#remaining'),'Entraînement sans chrono visible');
 const seen=new Set();
 for(let i=0;i<27;i++){
  fit();const [x,y]=read();a(x>0&&y>0,'Pas de zéro pendant la séance');
  const key=Tables.key(x,y);a(!seen.has(key),'Calcul répété sans nécessité '+key);seen.add(key);
  t+=x===3||y===3?5200:1400;
  digits(x*y);a(document.querySelector('.feedback')&&!document.querySelector('.feedback.wrong'),'Bonne réponse reconnue');
  click('[data-action="next"]');
 }
 fit();a(seen.size===27,'Série exhaustive');
 a(document.querySelector('#table-diagnostics'),'Bilan par table manquant');
 for(const n of [2,3,5])a(document.querySelector('[data-table-diagnostic="'+n+'"]'),'Table absente du bilan '+n);
 a(document.querySelector('.summary').textContent.includes('27/27'),'Score sans erreur');
 const table3=document.querySelector('[data-table-diagnostic="3"]');
 if(!document.hidden){a(table3.querySelector('.pace').textContent==='5,2 s','Temps médian propre à la table 3');a(table3.textContent.includes('demander plus de temps'),'Conseil de fluidité ciblé')}
 click('[data-action="restart"]');size(12);click('[data-action="start"]');
 for(let i=0;i<2;i++){
  const [x,y]=read();t+=2100;digits(x*(y===10?y-1:y+1));
  a(document.querySelector('.feedback.wrong'),'Erreur numérique reconnue');click('[data-action="next"]');
 }
 click('[data-action="skip"]');click('[data-action="next"]');
 click('[data-action="finish"]');fit();
 a(document.querySelector('#error-advice'),'Conseil en cas de réponse incorrecte');
 const corrections=[...document.querySelectorAll('.correction')];
 a(corrections.filter(el=>el.textContent.includes('Ta réponse :')).length===2,'Exactement deux erreurs numériques');
 a(corrections.filter(el=>el.textContent.includes('Calcul passé')).length===1,'Calcul passé distinct');
 click('[data-mode="test"]');size(27);click('[data-action="start"]');
 for(let i=0;i<27;i++){
   const [x,y]=read();t+=1500;digits(x*y);
   a(!document.querySelector('.feedback'),'Pas de correction pendant l’évaluation');fit();
 }
 a(document.querySelector('.summary').textContent.includes('27/27'),'Évaluation parfaite');
 document.documentElement.dataset.tablesCheck='ok';
} catch(e) {document.documentElement.dataset.tablesCheck='failed';document.body.append('TEST ERROR: '+e.message)}
</script>
"""
# La session est locale au navigateur et chaque profil est isolé.
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'tables.html'
    p.write_text(PAGE.read_text().replace('</body>', TEST+'</body>'))
    for width,height in [(1024,768),(768,1024),(390,844)]:
        cmd=[CHROME,'--headless','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-first-run',f'--window-size={width},{height}',f'--user-data-dir={d}/profile-{width}','--dump-dom',p.as_uri()]
        result=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
        if 'data-tables-check="ok"' not in result.stdout:
            print(result.stderr[-2000:]);print(result.stdout[-3000:]);raise SystemExit(f'Échec multiplications {width}x{height}')
        print(f'Multiplications : parcours complet {width}x{height} OK')
