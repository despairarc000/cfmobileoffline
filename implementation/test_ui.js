'use strict';
const {chromium}=require('playwright');
const fs=require('node:fs');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
const Example=require('./example.js');
const [app,clips,captures]=process.argv.slice(2);
if(!app||!clips)throw Error('Supply built HTML and a directory from make_clips.js');

async function run() {
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM||undefined});
  try {
    const page=await browser.newPage({viewport:{width:390,height:844},hasTouch:true,
      isMobile:true,acceptDownloads:true});
    page.setDefaultTimeout(16000);
    const errors=[],remote=[];
    page.on('pageerror',e=>errors.push(e.message));
    await page.route(/^https?:/,r=>{remote.push(r.request().url());r.abort();});
    await page.goto(pathToFileURL(path.resolve(app)).href);
    const el=id=>page.locator('#'+id);
    const content=async id=>el(id).textContent();
    const shot=async name=>{
      if(captures)await page.screenshot({path:path.join(captures,name+'.png'),fullPage:true});
    };
    const fits=async()=>{
      assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    };
    const point=async (x,y)=>{
      const target=el('stage');
      await target.scrollIntoViewIfNeeded();
      const b=await target.boundingBox();
      await page.touchscreen.tap(b.x+(x+0.5)*b.width/640,b.y+(y+0.5)*b.height/360);
    };
    const choose=async name=>{
      await el('file').setInputFiles(path.resolve(clips,name));
      await el('setup').waitFor({state:'visible'});
      await page.waitForFunction(()=>document.querySelector('#time').textContent==='0.0 s / 4.9 s');
    };
    async function selectMarks(){
      for(const p of Example.marks)await point(p.x,p.y);
      assert.ok(await el('scan').isEnabled(),await content('error'));
    }
    async function exportData() {
      const [download]=await Promise.all([page.waitForEvent('download'),el('save').click()]);
      const raw=fs.readFileSync(await download.path(),'utf8');
      assert.ok(!/\.mp4|\.webm|data:image|blob:|points|fileName|objectRef|coordinates/.test(raw));
      return JSON.parse(raw);
    }
    async function scan(){
      await el('scan').click();
      await el('context').waitFor({state:'visible'});
      await el('output').waitFor({state:'visible'});
    }
    async function normal(){
      await el('build').selectOption('normal');
      await el('tdm').check();
      await el('reviewed').check();
    }
    assert.equal(await content('peak'),'107 px');
    const demo=await exportData();
    assert.equal(demo.source,'generated-example');
    assert.equal(demo.samples.length,50);
    assert.equal(demo.summary.rawPeak,152);
    await el('play').tap();
    await page.waitForFunction(()=>Number(document.getElementById('seek').value)>1);
    await el('play').tap();
    await fits();
    console.log('PASS bundled replay and example export');
    for(const file of ['route.mp4','pan.mp4','cancel.mp4','loss.mp4','parallax.mp4','webm.webm']){
      await choose(file);
      if(file==='route.mp4'){
        await point(2,2);
        assert.ok(await el('error').isVisible());
        await point(302,229);await el('undo').tap();
        assert.ok(await el('scan').isDisabled());
        await point(302,229);
        await el('forward').tap();
        await page.waitForFunction(()=>document.querySelector('#time').textContent.startsWith('0.1'));
        assert.ok(await el('undo').isDisabled());
        await el('back').tap();
        await page.waitForFunction(()=>document.querySelector('#time').textContent.startsWith('0.0'));
        assert.ok(await el('back').isDisabled());
        await shot('choose');await fits();
      }
      await selectMarks();
      await scan();
      if(!['loss.mp4','parallax.mp4'].includes(file)) {
        assert.equal(await content('status'),'Measurements only');
        await el('tdm').check();await el('reviewed').check();
        await el('build').selectOption('stationary');
        assert.equal(await content('status'),'Measurements only');
      }
      await normal();
      await fits();
      const v=await exportData();
      for (const [i,s] of v.samples.entries()) {
        assert.equal(s.ms,i*100);
        assert.equal(s.decodedMs,s.ms);
      }
      if(['loss.mp4','parallax.mp4'].includes(file)) {
        assert.equal(v.problem.code,file==='loss.mp4'?'lost':'drift');
        assert.equal(v.summary,null);
        assert.equal(v.problem.ms,2000);
        assert.equal(v.samples.length,20);
        assert.equal(v.result,'inconclusive');
      } else {
        assert.equal(v.source,'local-video');
        assert.equal(v.samples.length,50);
        const pan=file==='pan.mp4', cancelled=file==='cancel.mp4';
        assert.equal(v.result,pan?'little-shift':'visible-shift');
        assert.equal(v.summary.peak,pan?0:cancelled?49:107);
        assert.equal(v.summary.rawPeak,pan?49:cancelled?0:152);
        let error=0;
        for (const [i,s] of v.samples.entries()){
          const expected=pan?0:cancelled?i:Example.travel[i];
          error=Math.max(error,Math.hypot(s.relative[0]-expected,s.relative[1]));
        }
        console.log(file,'max sample error',error);
        assert.ok(error<=1);
      }
      console.log('PASS',file,v.problem?.code||v.result,v.samples.length);
      if(file==='route.mp4'){
        await shot('review');
        await el('again').click();
        await el('setup').waitFor({state:'visible'});
        assert.ok(await el('output').isHidden());
        assert.ok(await el('scan').isDisabled());
        await el('seek').evaluate(e=>{e.value='42';e.dispatchEvent(new Event('input'));});
        await page.waitForFunction(()=>document.querySelector('#time').textContent.startsWith('4.2'));
        await point(302+Example.travel[42]-42,229);
        await point(117-42,130);await point(545-42,151);
        await el('scan').tap();
        await el('error').waitFor({state:'visible'});
        assert.match(await content('error'),/at least one second/);
        await el('demo').click();
        assert.equal(await content('status'),'Visible shift');
      } else await el('close').click();
      await el('setup').waitFor({state:'hidden'});
    }
    await choose('route.mp4');await selectMarks();await el('scan').click();
    await el('demo').click();
    assert.equal(await content('tier'),'Example results');
    const timing=await page.evaluate(async()=>{
      const fake=Object.create(LocalClip.prototype);
      const callbacks=[];
      fake.video={requestVideoFrameCallback:f=>callbacks.push(f),cancelVideoFrameCallback:()=>{}};
      fake.wait=async()=>{
        // A matching frame arrives after a callback left over from the previous seek.
        callbacks.shift()(0,{mediaTime:0.2});
        callbacks.shift()(0,{mediaTime:0.3});
      };
      const stamp=await fake.present(305);
      let drew=false;
      fake.last=900;fake.url='fixture';fake.present=async()=>null;
      try {
        await fake.read({drawImage:()=>{drew=true;}},300);
      } catch(e) { return [stamp,e.message,drew]; }
    });
    assert.deepEqual(timing,[300,'timing',false]);
    console.log('PASS stale presentation ignored and absent time rejected');
    await el('file').setInputFiles({name:'broken.mp4',mimeType:'video/mp4',buffer:Buffer.from('no')});
    await el('error').waitFor({state:'visible'});
    assert.equal(await content('tier'),'Example results');
    const desk=await browser.newPage({viewport:{width:1210,height:825}});
    await desk.goto(pathToFileURL(path.resolve(app)).href);
    assert.equal(await desk.locator('#peak').textContent(),'107 px');
    assert.ok(await desk.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    assert.deepEqual(remote,[]);
    assert.deepEqual(errors,[]);
    console.log('PASS interruption, invalid clip, phone and desktop layout, no external requests');
  } finally {await browser.close();}
}
run().catch(error=>{console.error(error);process.exitCode=1;});
