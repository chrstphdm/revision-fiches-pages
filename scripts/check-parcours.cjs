// Les fichiers sont servis à une origine isolée. Toute autre requête est une erreur.
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const path = require('node:path');
const fs = require('node:fs');
const stamp = path.resolve(__dirname, '../VERSION');
const version = fs.existsSync(stamp) ? fs.readFileSync(stamp,'utf8').trim() : '2';
const entries = require('../publications.json');
const root = 'https://recette.invalid/revision-fiches-pages/';
const catalogue = root + 'index.html';
const files = new Set(['index.html', ...entries.map(e => e.path)]);

function geography() {
  const click = id => document.getElementById(id).click();
  document.querySelectorAll('#modes button')[2].click();
  click('evalAll');
  click('evalStart');
  for (let n=0; n<62; n++) {
    const correct = [...document.querySelectorAll('#answers button')].find(b => b.textContent.trim()===queue[n].n);
    if (!correct) throw Error('Choix absent à la question '+(n+1));
    correct.click();
    click('next');
  }
  return document.querySelector('#question').textContent;
}

// Recalcul indépendant à partir de la consigne, avec saisie par le clavier de la fiche.
function arithmetic(mode) {
  function click(selector) { document.querySelector(selector).click(); }
  function fill(row, col, digit) {
    click('[data-cell="'+row+':'+col+'"]');
    click('[data-key="'+digit+'"]');
  }
  const training = mode==='practice';
  click('[data-mode="'+mode+'"]');
  for (let n=0; n<(training?6:8); n++) {
    const question = document.querySelector('.prompt').textContent;
    const add = question.includes('+');
    const operands = question.split(add?'+':'−').map(x=>x.trim());
    const width = add?4:3;
    operands.forEach((s,row) => [...s].forEach((d,j)=>fill(row,width-s.length+j,d)));
    if (training) click('#submit');
    const result = String(operands.map(Number).reduce((a,b)=>add?a+b:a-b));
    const first = width-Math.max(result.length,...operands.map(s=>s.length));
    let carry = 0;
    for (let c=width-1; c>=first; c--) {
      if (add) {
        const sum = operands.reduce((a,s)=>a+Number(s.at(c-width)||0),carry);
        carry = Math.floor(sum/10);
        if (carry) fill('note',c-1,carry);
      } else if (document.querySelector('.board [data-mark]')) {
        // Les exports antérieurs à la compensation utilisent une ligne de notes libres.
        const top = Number(operands[0].at(c-width)||0);
        const bottom = Number(operands[1].at(c-width)||0) + carry;
        carry = Number(top < bottom);
        if (carry) {
          click('[data-mark="note:'+c+'"]');
          click('[data-mark="lower:'+(c-1)+'"]');
        }
      }
      fill('res',c,result.at(c-width)||'0');
      if (training) click('#submit');
    }
    click('#submit');
  }
  return document.querySelector('#main .score').textContent;
}

(async()=>{
  const browser = await chromium.launch({executablePath:process.env.CHROME});
  try {
    const page = await browser.newPage({viewport:{width:1024,height:768},hasTouch:true});
    const errors = [];
    page.on('pageerror', e=>errors.push(e.message));
    await page.route('**/*', route=>{
      const url = route.request().url().split('?')[0];
      const file = url.slice(root.length);
      if (url.startsWith(root) && files.has(file))
        return route.fulfill({path:path.resolve(__dirname,'../docs',file)});
      errors.push(url);
      return route.abort();
    });
    for (const [width,height] of [[390,844],[768,1024],[1440,900],[1024,768]]) {
      await page.setViewportSize({width,height});
      await page.goto(catalogue);
      assert((await page.title()).endsWith('V'+version));
      assert.equal(await page.locator('footer span').first().innerText(),'Version '+version+' · Sans compte');
      assert.equal(await page.locator('#resume:visible').count(),0);
      assert.equal(await page.locator('.activity').count(),entries.filter(e=>e.distribution!=='pilot').length);
      assert.equal(await page.locator('main details[open]').count(),0);
      assert(await page.locator('main summary').evaluateAll(nodes=>nodes.every(el=>el.getBoundingClientRect().bottom<=innerHeight)));
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
      if (process.env.SCREENSHOTS)
        await page.screenshot({path:path.join(process.env.SCREENSHOTS,'catalogue-'+width+'.png')});
      for (const summary of await page.locator('main details summary').all()) await summary.tap();
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
      const thumbnails=page.locator('main details a img');
      assert.equal(await thumbnails.count(),entries.reduce((n,e)=>n+(e.themes?.length||0),0));
      await thumbnails.evaluateAll(images=>Promise.all(images.map(img=>img.decode())));
      assert(await page.locator('main a[href],main summary').evaluateAll(nodes=>nodes.every(el=>el.getBoundingClientRect().height>=44)));
    }
    const links = await page.locator('main a[href*=".html"]').evaluateAll(as=>as.map(a=>a.href));
    const expected = entries.filter(e=>e.distribution!=='pilot').flatMap(e=>
      [root+e.path,...(e.themes||[]).map(t=>root+e.path+'?theme='+t.id)]);
    assert.deepEqual([...links].sort(),expected.sort());
    const pilot = entries.find(e=>e.distribution==='pilot');
    assert(pilot && !links.some(l=>l.startsWith(root+pilot.path)));
    for (const link of [...links,root+pilot.path]) {
      if (link===root+pilot.path) await page.goto(link);
      else {
        const a = page.locator('main a[href="'+link.slice(root.length)+'"]');
        const closed = a.locator('xpath=ancestor::details[not(@open)]');
        if (await closed.count()) await closed.locator('summary').tap();
        await a.tap();
        await page.waitForURL(link);
      }
      const {pathname,searchParams} = new URL(link);
      const slug = searchParams.get('theme');
      if (slug) {
        if (pathname.endsWith('geographie.html'))
          assert(await page.evaluate(s=>theme===PACK.themeSlugs[s],slug),link);
        else if (pathname.endsWith('antiquite.html'))
          assert.deepEqual(await page.locator('.topic input:checked').evaluateAll(es=>es.map(e=>e.value)),[slug],link);
        else if (pathname.endsWith('calcul-pose.html'))
          assert.equal(await page.locator('#types [aria-pressed=true]').getAttribute('data-type'),slug==='additions'?'add':'sub',link);
        else
          assert.deepEqual(await page.locator('#tables [aria-pressed=true]').evaluateAll(es=>es.map(e=>e.dataset.table)),[slug.slice(6)],link);
      } else if (pathname.endsWith('geographie.html')) {
        assert.match(await page.evaluate(geography),/^62 bonnes réponses sur 62/);
        console.log('Atlas 62/62');
      } else if (pathname.endsWith('calcul-pose.html')) {
        assert.equal(await page.evaluate(arithmetic,'exam'),'8 / 8');
        await page.reload();
        assert.equal(await page.evaluate(arithmetic,'practice'),'6 / 6');
        console.log('Calcul posé 8/8 et 6/6');
      }
      if(version!=='2'){
        const footer=page.locator('footer[data-version]');
        assert.equal(await footer.innerText(),'Version '+version);
        assert(await footer.isVisible());
      }
      const back = page.locator('a[href$="index.html"]').first();
      assert.equal(await back.evaluate(a=>a.href),catalogue,link);
      await back.tap();
      await page.waitForURL(catalogue);
    }
    const destinations=await page.locator('main a.activity').evaluateAll(as=>as.map(a=>a.href));
    for(const [width,height] of [[390,844],[1024,768]]){
      await page.setViewportSize({width,height});
      await page.tap('#site-toggle');
      const menu=page.locator('#site-sheets');
      assert.deepEqual(await menu.locator('a').evaluateAll(as=>as.map(a=>a.href)),destinations);
      await menu.locator('a[href$="tables-de-multiplication.html"]').tap();
      await page.waitForURL('**/tables-de-multiplication.html');
      await page.tap('[data-mode=train]');
      await page.tap('[data-action=start]');
      await page.tap('[data-digit="2"]');
      await page.tap('#site-toggle');
      assert.equal(await menu.locator('[aria-current]').innerText(),'Tables de multiplication');
      await page.evaluate(()=>Promise.all(document.getElementById("site-sheets").getAnimations().map(anim=>anim.finished)));
      if(process.env.SCREENSHOTS)
        await page.screenshot({path:path.join(process.env.SCREENSHOTS,'menu-'+width+'.png')});
      const calcul=menu.locator('a[href$="calcul-pose.html"]');
      let prompts=0;
      page.once('dialog',d=>{prompts++;return d.dismiss()});
      await calcul.tap();
      assert.equal(prompts,1);
      assert.equal(await page.locator('#answerDisplay').innerText(),'2');
      assert(!await menu.isVisible());
      await page.tap('#site-toggle');
      page.once('dialog',d=>{prompts++;return d.accept()});
      await calcul.tap();
      await page.waitForURL('**/calcul-pose.html');
      assert.equal(prompts,2);
      await page.tap('#catalogue');
      await page.waitForURL(catalogue);
    }
    console.log('Navigation entre fiches, annulation et confirmation OK');
    const history=entries.find(e=>e.resumeKey);
    await page.goto(root+history.path);
    await page.tap('[data-mode=exam]');
    await page.tap('#start');
    await page.tap('[data-answer="1"]');
    await page.tap('#validate-answer');
    await page.tap('#next');
    await page.tap('[data-answer="2"]');
    const before=await page.evaluate(()=>localStorage.getItem(STORAGE));
    await page.tap('#catalogue');
    await page.waitForURL(catalogue);
    await page.waitForSelector('#resume');
    for (const [width,height] of [[390,844],[768,1024],[1024,768]]) {
      await page.setViewportSize({width,height});
      assert(await page.locator('main summary').evaluateAll(nodes=>nodes.every(el=>el.getBoundingClientRect().bottom<=innerHeight)));
      if (process.env.SCREENSHOTS)
        await page.screenshot({path:path.join(process.env.SCREENSHOTS,'reprise-'+width+'.png')});
    }
    assert.equal(await page.evaluate(k=>localStorage.getItem(k),history.resumeKey),before);
    await page.tap('#resume');
    await page.waitForSelector('#validate-answer');
    assert.deepEqual(await page.evaluate(()=>[session.index,session.results.length,session.options.indexOf(pendingExamChoice())]),[1,1,2]);
    await page.goto(catalogue);
    // Profil de test seulement. Le catalogue ne réécrit jamais une sauvegarde illisible.
    await page.evaluate(k=>localStorage.setItem(k,'{bad'),history.resumeKey);
    await page.reload();
    assert.equal(await page.locator('#resume:visible').count(),0);
    assert.equal(await page.evaluate(k=>localStorage.getItem(k),history.resumeKey),'{bad');
    assert.deepEqual(errors,[]);
    console.log(links.length+' liens vérifiés, pilote séparé, retours au catalogue et réseau OK');
  } finally { await browser.close(); }
})().catch(err=>{console.error(err);process.exitCode=1;});
