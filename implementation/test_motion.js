'use strict';
const assert=require('node:assert/strict');
const {Track,report,mark}=require('./motion.js');
const context={build:'normal',tdm:true,reviewed:true};
const marks=[{x:145,y:110},{x:55,y:48},{x:227,y:51}];
let count=0;
function test(name,run) {run(); count++; console.log('PASS',name);}
function frame({pan=0,dy=0,subject=0,sy=0,drift=0,contrast=1,duplicate=false,hidden=false}={}) {
  const w=320,h=180,a=new Uint8Array(w*h).fill(80);
  function stamp(index,x,y) {
    let u=51+index;
    for(let j=-12;j<=12;j++)for(let k=-12;k<=12;k++) {
      u=(u*1664525+1013904223)>>>0;
      a[(y+j)*w+x+k]=70+Math.floor((u>>>25)*contrast);
    }
  }
  marks.forEach(({x,y},i)=>{
    if(!i && hidden) return;
    stamp(i,x+pan+(i===0?subject:i===2?drift:0),y+dy+(i===0?sy:0));
  });
  if(duplicate) stamp(0,marks[0].x+23,marks[0].y);
  return {a,w,h};
}
function run(step) {
  const t=new Track(frame(),marks);
  for(let i=1;i<=20;i++) if(!t.add(frame(step(i)),100*i))break;
  return t;
}
const output=t=>report(t,'video',context);
const fixed=run(i=>({pan:2*i,dy:i}));
test('camera-only translation',()=>{
  const v=output(fixed);assert.equal(v.result,'little-shift');
  assert.equal(v.summary.peak,0);assert.equal(v.summary.quietMs,2000);
  assert.equal(v.summary.rawPeak,44.72);
});
test('subject exactly cancelled on screen',()=>{
  const v=output(run(i=>({pan:2*i,subject:-2*i})));
  assert.equal(v.summary.rawPeak,0);assert.equal(v.summary.peak,40);
  assert.equal(v.result,'visible-shift');
});
test('return to start and a short hold',()=>{
  const v=output(run(i=>({pan:i,subject:4*Math.min(i,6,20-i)})));
  assert.equal(v.summary.peak,24);assert.equal(v.summary.final,0);
  assert.equal(v.summary.quietMs,800);assert.equal(v.result,'visible-shift');
});
test('two axes and contrast variation',()=>{
  const v=output(run(i=>({pan:-i,dy:i,subject:2*i,sy:i,contrast:0.75})));
  assert.equal(v.summary.peak,44.72);
});
test('small shift stays uncertain',()=>assert.equal(
  output(run(i=>({pan:i,subject:Math.min(6,i)}))).result,'inconclusive'));
for(const [name,ctx] of Object.entries({unknown:{},diagnostic:{...context,build:'stationary'},
  unconfirmed:{...context,reviewed:false},other:{...context,tdm:false}}))
  test(name+' is review only',()=>assert.equal(report(fixed,'video',ctx).result,'review-only'));
test('example cannot record an ordinary match',()=>assert.equal(
  report(fixed,'demo',context).context.build,'synthetic'));
for(const [code,change] of Object.entries({drift:{drift:5},lost:{hidden:true},
  ambiguous:{duplicate:true},jump:{pan:14,subject:24}})) {
  test('stop on '+code,()=>{
    const t=run(i=>i<15?{pan:i}:{...change});
    const v=output(t); assert.equal(v.problem?.code,code);assert.equal(v.summary,null);
    assert.equal(v.samples.length,15);assert.equal(t.add(frame(),1600),false);
  });
}
test('frozen image',()=>assert.equal(output(run(()=>({}))).problem.code,'frozen'));
test('ambiguous or invalid marks',()=>{
  assert.equal(mark(frame(),[],{x:2,y:40}),'edge');
  assert.equal(mark(frame(),[],{x:142,y:31}),'flat');
  assert.equal(mark(frame(),[marks[0]],marks[0]),'overlap');
  assert.equal(mark(frame(),marks.slice(0,2),{x:91,y:47}),'spread');
});
test('clock gaps and reversal',()=>{
  for(const ms of [100,45,330]){
    const t=new Track(frame(),marks);t.add(frame({pan:1}),100);
    assert.equal(t.add(frame({pan:2}),ms),false);assert.equal(t.problem.code,'gap');
  }
});
test('frame shape and short runs',()=>{
  const t=new Track(frame(),marks);assert.equal(output(t).problem.code,'brief');
  t.add({...frame(),h:200},100);assert.equal(output(t).problem.code,'size');
});
test('report omits private and engine fields',()=>{
  const v=report(fixed,'video',{...context,fileName:'abc.mov',birthID:56,operation:'ACK'});
  assert.ok(!/abc.mov|birthID|operation|points|frameData/.test(JSON.stringify(v)));
});
console.log(count+' test groups passed');
