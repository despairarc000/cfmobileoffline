// Optional independent calibration using the previously rendered portrait replay.
// Supply your own local copy. No video is fetched, copied into Git or uploaded.
'use strict';
const fs=require('node:fs'), path=require('node:path'), {pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const {chromium}=require('playwright');
const [app,video,trace]=process.argv.slice(2);
if(!app||!video||!trace)throw Error('Expected bundle, prior replay and Godot detour JSON.');
const expected='9c5d60c27fde3ece6a4fbcd840d668a9816e9fa0e77341af1ce5f519677475df';
assert.equal(createHash('sha256').update(fs.readFileSync(video)).digest('hex'),expected);
const d=JSON.parse(fs.readFileSync(trace,'utf8'));
assert.equal(d.hz,60);assert.equal(d.scenario,'detour');
assert.deepEqual(d.arrivals,[1]);
async function run() {
  const b=await chromium.launch({executablePath:process.env.CHROMIUM||undefined});
  try {
    const p=await b.newPage({viewport:{width:390,height:844},hasTouch:true,isMobile:true});
    await p.goto(pathToFileURL(path.resolve(app)).href);
    const el=id=>p.locator('#'+id);
    await el('file').setInputFiles(path.resolve(video));
    await p.waitForFunction(()=>document.querySelector('#time').textContent.endsWith('27.2 s'));
    const box=await el('stage').boundingBox();
    // Lower trace, centre barrier corner and the stationary goal in the 720x1024 drawing.
    for(const [x,y] of [[96,741],[316,653],[624,741]])
      await p.touchscreen.tap(box.x+x*box.width/720,box.y+y*box.height/1024);
    assert.ok(await el('scan').isEnabled());
    await el('scan').click();
    await el('output').waitFor({state:'visible',timeout:60000});
    const [download]=await Promise.all([p.waitForEvent('download'),el('save').click()]);
    const report=JSON.parse(fs.readFileSync(await download.path(),'utf8'));
    assert.equal(report.result,'review-only');
    assert.equal(report.samples.length,51);
    assert.deepEqual(report.frame,[450,640]);
    const errors=report.samples.map((s,i)=>{
      assert.equal(s.ms,i*100);assert.equal(s.decodedMs,s.ms);
      const [,x,z]=d.points.find(k=>k[0]===s.ms);
      // Original drawing uses 44 pixels per metre, reduced to 640/1024 in analysis.
      const scale=44*640/1024;
      return Math.hypot((x-d.start[0])*scale-s.relative[0],(z-d.start[1])*scale-s.relative[1]);
    });
    const worst=Math.max(...errors);
    console.log('Independent replay',errors.length,'frames, max error',worst,
      'mean',errors.reduce((a,b)=>a+b,0)/errors.length);
    assert.ok(worst<=1);
  } finally {await b.close();}
}
run().catch(e=>{console.error(e);process.exitCode=1;});
