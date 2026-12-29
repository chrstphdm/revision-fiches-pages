#!/usr/bin/env python3
"""Exécute le parcours d'histoire dans Chrome, sans réseau ni dépendance npm."""
from pathlib import Path
import os, shutil, tempfile, subprocess
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1] / 'docs'
CHROME = os.getenv('CHROME') or shutil.which('google-chrome') or shutil.which('chromium')
if not CHROME:
    raise SystemExit('Chrome indisponible')
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
    def handle_starttag(self, tag, attrs):
        if tag == 'a' and 'href' in dict(attrs):
            self.links.append(dict(attrs)['href'])
links=Links()
links.feed((ROOT/'index.html').read_text())
for href in links.links:
    u=urlsplit(href)
    if not u.scheme and u.path:
        assert (ROOT/unquote(u.path)).is_file(), href
TEST = r"""
<script>
try {
 const a=(condition,message)=>{if(!condition)throw Error(message)};
 const fit=()=>a(document.documentElement.scrollWidth<=innerWidth+1,'Débordement horizontal');
 const click=s=>{const e=document.querySelector(s);a(e,'Contrôle absent : '+s);e.click()};
 const choose=answerText=>{const b=[...document.querySelectorAll('[data-answer]')].find(e=>session.options[Number(e.dataset.answer)]===answerText);a(b,'Choix absent');b.click()};
 const testOrder=()=>a(session.ids.every((id,i)=>i===0||RANK.get(session.ids[i-1])<RANK.get(id)),'Ordre chronologique');
 const clean=()=>{state.sessions={};state.stats={};selected=new Set(Object.keys(THEMES));mode='train';size='all';mixed=false;home()};
 clean();fit();
 a(document.querySelectorAll('.trail li').length===4,'Frise accueil');
 click('#start');fit();testOrder();a(session.ids.length===32,'32 questions');
 const q0=BY.get(session.ids[0]);const prompt0=document.querySelector('#question').textContent;
 choose(q0.options.find(x=>x!==q0.answer));
 a(document.querySelector('#feedback').textContent.includes('Pas encore'),'Erreur');
 choose(q0.answer);
 a(!document.querySelector('.choices'),'Les anciens choix doivent disparaître');
 a(document.querySelector('#feedback').textContent.includes('Correction de la question 1 / 32'),'Correction identifiée');
 a(document.querySelector('#question').textContent===prompt0,'Question conservée');
 a(document.querySelector('.correction-grid .visual'),'Illustration de correction');
 a(state.stats[q0.id].streak===0,'Erreur mémorisée');fit();
 click('#next');click('#pause');click('#resume');a(session.index===1,'Reprise');
 for(let i=1;i<32;i++){
   const q=BY.get(session.ids[session.index]);
   a(document.querySelector('[aria-current=step] .trail-name').textContent===chapters.find(c=>c.id===q.theme).short,'Période active');
   choose(q.answer);a(!document.querySelector('.choices'),'Correction sans choix');fit();
   click('#next');
 }
 a(screen==='summary'&&session.done,'Bilan complet');
 click('#home');size=5;mode='train';state.stats={'monuments-11':{due:0,errors:99,streak:0}};begin();testOrder();
 a(session.ids.includes('monuments-11'),'Priorité adaptative');
 home();mode='exam';size=5;mixed=false;begin();testOrder();a(!document.querySelector('.trail').textContent.includes('3300'),'Dates masquées en examen');
 const saved=JSON.stringify(state.stats);
 for(let i=0;i<5;i++){
  const q=BY.get(session.ids[session.index]);choose(q.answer);
  a(document.querySelector('#feedback').textContent.includes('Réponse enregistrée'),'Réponse enregistrée');
  a(!document.querySelector('.correction-grid'),'Pas de correction en examen');click('#next');
 }
 a(document.querySelector('.stats').textContent.includes('5/5'),'Score examen');
 a(JSON.stringify(state.stats)===saved,'Évaluation indépendante');
 home();mode='discover';selected=new Set(['monuments']);begin();fit();a(document.querySelector('.visual'),'Découverte imagée');
 document.documentElement.dataset.browserCheck='ok';
} catch(e){document.documentElement.dataset.browserCheck='failed';document.body.append('TEST ERROR: '+e.message)}
</script>
"""
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'antiquite.html'
    html=(ROOT/'fiches/ce2/histoire/antiquite.html').read_text()
    p.write_text(html.replace('</body>', TEST+'</body>'))
    for width,height in [(1024,768),(768,1024),(390,844)]:
        cmd=[CHROME,'--headless','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-first-run',f'--window-size={width},{height}',f'--user-data-dir={d}/profile-{width}','--dump-dom',p.as_uri()]
        result=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
        if 'data-browser-check="ok"' not in result.stdout:
            print(result.stderr[-2000:]);print(result.stdout[-2000:]);raise SystemExit(f'Échec navigateur {width}x{height}')
        print(f'Parcours Antiquité {width}x{height} : OK')
