#!/usr/bin/env python3
"""Exécute le parcours d'histoire dans Chrome, sans réseau ni dépendance npm."""
from pathlib import Path
import os, shutil, tempfile, subprocess, concurrent.futures, json, re, html as html_lib
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1] / 'docs'
PAGE = ROOT / os.environ.get('ANTIQUITE_PAGE','fiches/ce2/histoire/antiquite.html')
assert PAGE.resolve().is_relative_to(ROOT.resolve()) and PAGE.is_file()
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
 const pilot=__PILOT__;
 a(STORAGE===(pilot?'revision-fiches.antiquite.collection-pilot.v1':'revision-fiches.antiquite.v1'),'Sauvegarde distincte');
 const expected=pilot?32:39;
 const expectedPhotos=expected===32?19:25;
 const expectedPhotoQuestions=expected===32?26:33;
 const fit=()=>a(document.documentElement.scrollWidth<=innerWidth+1,'Débordement horizontal');
 const click=s=>{const e=document.querySelector(s);a(e,'Contrôle absent : '+s);e.click()};
 const selectAnswer=answerText=>{const b=[...document.querySelectorAll('[data-answer]')].find(e=>session.options[Number(e.dataset.answer)]===answerText);a(b,'Choix absent');b.click()};
 const choose=answerText=>{selectAnswer(answerText);if(mode==='exam')click('#validate-answer')};
 const testOrder=()=>a(session.ids.every((id,i)=>i===0||RANK.get(session.ids[i-1])<RANK.get(id)),'Ordre chronologique');
 const clean=()=>{state.sessions={};state.stats={};selected=new Set(Object.keys(THEMES));mode='train';size='all';mixed=false;home()};
 clean();fit();
 const rules=[...document.styleSheets].flatMap(sheet=>[...sheet.cssRules]);
 a(!rules.some(r=>r.selectorText?.includes('.choice:hover')),'Survol neutre des réponses');
 const neutral=()=>{
   const choices=[...document.querySelectorAll('.choice')];
   a(choices.length===3&&choices.every(b=>b.dataset.state==='unanswered'&&!b.disabled&&!b.classList.contains('wrong')),'Trois choix neutres et disponibles');
   a(!document.querySelector('.answer-status')&&!document.querySelector('#feedback'),'Aucune erreur avant réponse');
   const styles=choices.map(b=>{const c=getComputedStyle(b);return [c.backgroundColor,c.borderColor,c.color].join('|')});
   a(new Set(styles).size===1,'Aspect identique de tous les choix');
 };
 begin(['ecriture-7','gaulois-1','gaulois-2']);
 choose('Le code Morse');choose('L’alphabet grec');click('#next');
 a(session.ids[session.index]==='gaulois-1','Transition vers les Gaulois');neutral();
 click('#previous');click('#next');neutral();
 choose('La Mésopotamie');a(document.querySelectorAll('.choice[data-state=attempted]:disabled').length===1,'Seule réponse saisie désactivée');
 a(document.querySelector('.answer-status')?.textContent==='Réponse incorrecte','Erreur explicitement identifiée');
 click('#pause');click('#resume');a(document.querySelector('.answer-status'),'Tentative réellement saisie conservée');
 choose('La Gaule');click('#next');neutral();
 home();mode='exam';begin(['gaulois-1']);neutral();
 clean();fit();
 if(pilot){a(document.querySelectorAll('.theme-document').length===4,'4 photos des thèmes');a(getComputedStyle(document.querySelector('header')).backgroundColor==='rgb(40, 48, 68)','En-tête Collection');a(document.querySelector('.theme-credits'),'Crédits photos des thèmes')}
 a(document.querySelectorAll('.trail li').length===(pilot?0:4),'Frise accueil');
 click('#start');fit();testOrder();a(session.ids.length===expected,'Nombre de questions');
 const q0=BY.get(session.ids[0]);const prompt0=document.querySelector('#question').textContent;
 choose(q0.options.find(x=>x!==q0.answer));
 a(document.querySelector('#feedback').textContent.includes('Pas encore'),'Erreur');
 choose(q0.answer);
 a(!document.querySelector('.choices'),'Les anciens choix doivent disparaître');
 a(document.querySelector('#feedback').textContent.includes('Correction de la question 1 / '+expected),'Correction identifiée');
 a(document.querySelector('#question').textContent===prompt0,'Question conservée');
 a(document.querySelector('.correction-grid .visual'),'Illustration de correction');
 a(Object.keys(PHOTOS).length===expectedPhotos,'Nombre de photographies');
 a(Q.filter(q=>q.photo).length===expectedPhotoQuestions,'Questions avec photographie');
 a(document.querySelector('.document-photo img').src.startsWith('data:image/webp;base64,'),'Photo autonome');
 a(document.querySelector('.document-observe'),'Observation guidée');
 a(document.querySelector('.correction-grid #next'),'Suite disponible près de la correction');
 a(document.querySelector('.document-credit a[href*="commons.wikimedia.org"]'),'Source visible après correction');
 click('.document-diagram summary');a(document.querySelector('.document-diagram').open,'Schéma accessible');
 fit();
 a(state.stats[q0.id].streak===0,'Erreur mémorisée');fit();
 click('#next');click('#pause');click('#resume');a(session.index===1,'Reprise');
 const q1=BY.get(session.ids[1]);choose(q1.options.find(x=>x!==q1.answer));
 const savedAttempt=JSON.stringify([session.results,session.attempts,session.options,state.stats]);
 click('#previous');fit();a(document.querySelector('.correction-label').textContent.includes('Relecture'),'Relecture');
 a(document.querySelector('#previous').disabled,'Premier précédent désactivé');
 click('#pause');click('#resume');a(shownIndex()===0,'Reprise de la relecture');
 click('#return-current');a(shownIndex()===1,'Retour question en cours');
 a(JSON.stringify([session.results,session.attempts,session.options,state.stats])===savedAttempt,'Tentative préservée');
 click('#previous');click('#next');a(shownIndex()===1,'Retour via suivant');
 for(let i=1;i<expected;i++){
   const q=BY.get(session.ids[session.index]);
   a(document.querySelector('[aria-current=step] .trail-name').textContent===chapters.find(c=>c.id===q.theme).short,'Période active');
   if(q.promptVisual){
     a(document.querySelector('.document-photo img'),'Reconnaissance visuelle réelle');
     a(!document.querySelector('.document-credit'),'Crédit masqué avant réponse');
     a(!document.querySelector('.document-title'),'Légende non révélatrice');
   }
   choose(q.answer);a(!document.querySelector('.choices'),'Correction sans choix');fit();
   if(q.photo)a(document.querySelector('.document-photo img'),'Photo présente : '+q.id);
   else a(!document.querySelector('.document-photo'),'Pas de photo décorative : '+q.id);
   click('#next');
 }
 a(screen==='summary'&&session.done,'Bilan complet');
 const scoreSnapshot=JSON.stringify([session.results,state.stats]);click('#previous');fit();a(reviewing(),'Relecture depuis bilan');click('#next');a(screen==='summary','Retour bilan');a(JSON.stringify([session.results,state.stats])===scoreSnapshot,'Bilan inchangé');
 click('#home');size=5;mode='train';state.stats={'monuments-11':{due:0,errors:99,streak:0}};begin();testOrder();
 a(session.ids.includes('monuments-11'),'Priorité adaptative');
 home();mode='exam';size=5;mixed=false;render();a(!document.querySelector('.theme-document'),'Pas de photos de thèmes en évaluation');begin();testOrder();a(!document.querySelector('.trail'),'Frise masquée en examen');
 const saved=JSON.stringify(state.stats);
 for(let i=0;i<5;i++){
  const q=BY.get(session.ids[session.index]);choose(q.answer);
  a(document.querySelector('#feedback').textContent.includes('Réponse enregistrée'),'Réponse enregistrée');
  a(!document.querySelector('.correction-grid'),'Pas de correction en examen');a(!document.querySelector('#previous'),'Pas de retour en examen');click('#next');
 }
 a(document.querySelector('.stats').textContent.includes('5/5'),'Score examen');
 a(JSON.stringify(state.stats)===saved,'Évaluation indépendante');
 // L'évaluation complète doit accepter chaque bonne réponse exactement une fois,
 // sans qu'une sélection (modifiée ou non) soit prise pour une validation.
 for(const shuffle of [false,true]){
   clean();mode='exam';size='all';mixed=shuffle;begin();fit();if(!shuffle)testOrder();
   a(session.ids.length===expected,'Évaluation complète');
   for(let i=0;i<expected;i++){
     const q=BY.get(session.ids[session.index]);
     a(!document.querySelector('.trail,.theme-document,.correction-grid'),'Examen sans indice');
     a(!document.querySelector('.lesson-top').textContent.includes(q.topic),'Chapitre masqué');
     const originalIndex=session.index;
     const wrong=q.options.find(x=>x!==q.answer);
     selectAnswer(wrong);a(session.results.length===i,'Sélection provisoire non notée');
     selectAnswer(q.answer);a(session.results.length===i,'Modification de la sélection non notée');
     const validation=document.querySelector('#validate-answer');
     a(validation&&!validation.disabled,'Validation explicite disponible');
     validation.click();validation.click();
     a(session.results.length===i+1&&session.index===originalIndex,'Un seul enregistrement malgré double validation');
     a(session.results.at(-1).chosen===q.answer&&session.results.at(-1).correct,'Bonne réponse exacte enregistrée');
     click('#next');fit();
   }
   a(screen==='summary'&&document.querySelector('.stats').textContent.includes(expected+'/'+expected),'Score parfait en évaluation complète');
   a(document.querySelectorAll('[data-result-status="correct"]').length===expected&&document.querySelectorAll('[data-result-status="incorrect"],[data-result-status="unanswered"]').length===0,'Toutes les bonnes réponses distinctes au bilan');
   click('#home');click('#resume');a(document.querySelector('.stats').textContent.includes(expected+'/'+expected),'Dernier bilan disponible');
   a(session.results.every(r=>r.chosen===BY.get(r.id).answer),'Toutes les réponses exactes traçables');
 }
 // Une non-réponse et une vraie erreur sont des catégories distinctes.
 clean();mode='exam';begin(['gaulois-1','gaulois-2','gaulois-3']);
 click('#skip');click('#next');choose(BY.get(session.ids[session.index]).options.find(v=>v!==BY.get(session.ids[session.index]).answer));click('#next');
 choose(BY.get(session.ids[session.index]).answer);click('#next');
 a(screen==='summary'&&session.results.filter(r=>r.chosen===null).length===1,'Une question passée');
 a(session.results.filter(r=>r.chosen!==null&&!r.correct).length===1,'Une vraie erreur');
 a(document.querySelector('.stats').textContent.includes('1/3'),'Score exact avec erreur et non réponse');
 for(const status of ['correct','incorrect','unanswered'])a(document.querySelectorAll('[data-result-status="'+status+'"]').length===1,'Statut du bilan '+status);
 home();mode='discover';selected=new Set(['monuments']);begin();fit();a(document.querySelector('.visual'),'Découverte imagée');click('#next');click('#previous');a(session.index===0,'Retour découverte');while(screen==='session')next();click('#previous');a(session.index===session.ids.length-1,'Revoir depuis bilan découverte');fit();
 document.documentElement.dataset.browserCheck='ok';
} catch(e){document.documentElement.dataset.browserCheck='failed';document.body.append('TEST ERROR: '+e.message)}
</script>
"""
TEST = TEST.replace('__PILOT__', json.dumps(PAGE.parent.name == 'essais'))
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'antiquite.html'
    html=PAGE.read_text()
    p.write_text(html.replace('</body>', TEST+'</body>'))
    for width,height in [(1024,768),(768,1024),(390,844)]:
        cmd=[CHROME,'--headless','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-first-run',f'--window-size={width},{height}',f'--user-data-dir={d}/profile-{width}','--dump-dom',p.as_uri()]
        result=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
        if 'data-browser-check="ok"' not in result.stdout:
            print(result.stderr[-2000:]);print(result.stdout[-2000:]);raise SystemExit(f'Échec navigateur {width}x{height}')
        print(f'Parcours Antiquité {width}x{height} : OK')
    # Load every embedded photo in one document. The load event waits for actual
    # image transfers/decoding instead of racing headless virtual time.
    media=json.loads(re.search(r'^const PHOTOS=(.*);$',html,re.M).group(1))
    assert len(media)==(19 if PAGE.parent.name=='essais' else 25)
    proof=Path(d)/'media.html'
    tags=''.join(f'<img src="{photo["src"]}" data-width="{photo["width"]}" data-height="{photo["height"]}" alt="{html_lib.escape(key)}">' for key,photo in media.items())
    proof.write_text('<!doctype html><html><body>'+tags+"""<script>
window.addEventListener('load',()=>{
 const images=[...document.images];
 document.documentElement.dataset.photoCheck=images.length===document.querySelectorAll('img[data-width]').length&&images.every(img=>img.complete&&img.naturalWidth===Number(img.dataset.width)&&img.naturalHeight===Number(img.dataset.height))?'ok':'failed';
});
</script></body></html>""")
    cmd=[CHROME,'--headless','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-first-run',f'--user-data-dir={d}/photo-check','--dump-dom',proof.as_uri()]
    result=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
    if 'data-photo-check="ok"' not in result.stdout:
        raise SystemExit('Échec du décodage des photographies')
    print(f'{len(media)} photographies décodées par Chrome : OK')
    # Traditional headless captures allow a visual review of actual rendered screens.
    screenshots=os.environ.get('SCREENSHOTS')
    if screenshots:
        dest=Path(screenshots).resolve();dest.mkdir(parents=True,exist_ok=True)
        scenarios=[
            ('accueil-paysage',1024,768,None,False),
            ('accueil-portrait',768,1024,None,False),
            ('argile-paysage',1024,768,'ecriture-3',True),
            ('hieroglyphes-portrait',768,1024,'ecriture-5',True),
            ('monument-question',1024,768,'monuments-1',False),
            ('amphitheatre-portrait',768,1024,'monuments-5',True),
            ('argile-mobile',390,844,'ecriture-3',True),
        ]
        if PAGE.parent.name!='essais':
            scenarios.extend([('maison-gauloise',768,1024,'gaulois-7',True),('reddition',1024,768,'conquete-5',True),('villa',768,1024,'conquete-9',True),('ville',1024,768,'monuments-12',True)])
        def shot(scenario):
            name,width,height,qid,answered=scenario
            if PAGE.parent.name=='essais':name='collection-'+name
            file=Path(d)/f'{name}.html'
            js=f"<script>state.sessions={{}};state.stats={{}};mode='train';selected=new Set(Object.keys(THEMES));size='all';"+(f"begin(['{qid}']);" if qid else 'home();')+("setTimeout(()=>{answer(BY.get(session.ids[session.index]).answer);window.scrollTo(0,0)},150);" if answered else '')+"</script>"
            file.write_text(html.replace('</body>',js+'</body>'))
            cmd=[CHROME,'--headless','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-first-run','--hide-scrollbars',f'--window-size={width},{height}',f'--user-data-dir={d}/shot-{name}','--virtual-time-budget=2000',f'--screenshot={dest}/{name}.png',file.as_uri()]
            subprocess.run(cmd,capture_output=True,check=True,timeout=60)
            assert (dest/f'{name}.png').stat().st_size>5000
            print(f'Capture {name} : OK')
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(shot,scenarios))

if not os.environ.get('ANTIQUITE_PAGE') and (ROOT/'essais/antiquite-collection.html').is_file():
    subprocess.run([__import__('sys').executable, __file__], env={**os.environ,'ANTIQUITE_PAGE':'essais/antiquite-collection.html'}, check=True)
