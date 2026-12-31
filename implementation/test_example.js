'use strict';
const assert=require('node:assert/strict');
const {createCanvas}=require('@napi-rs/canvas');
const Example=require('./example.js');
const Motion=require('./motion.js');
const g=createCanvas(640,360).getContext('2d');
let track;
for(let i=0;i<Example.travel.length;i++) {
  Example.render(g,i);
  const frame=Motion.gray(g.getImageData(0,0,640,360));
  if(!i)track=new Motion.Track(frame,Example.marks);
  else track.add(frame,i*100);
  assert.equal(track.problem,undefined,JSON.stringify(track.problem));
  const p=track.rows.at(-1);
  assert.deepEqual(p.relative,{x:Example.travel[i],y:0});
  assert.deepEqual(p.background,{x:0-i,y:0});
  assert.deepEqual(p.raw,{x:Example.travel[i]-i,y:0});
}
const v=Motion.report(track,'demo');
assert.equal(v.result,'visible-shift');
assert.equal(v.summary.peak,107);
assert.equal(v.summary.final,103);
console.log('All',v.samples.length,'example positions agree',v.summary);
