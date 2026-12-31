// Generates only temporary calibration media, never real match footage.
'use strict';
const {spawn}=require('node:child_process');
const {once}=require('node:events');
const {join}=require('node:path');
const {createCanvas}=require('@napi-rs/canvas');
const Example=require('./example.js');
const directory=process.argv[2];
if(!directory)throw Error('Pass a scratch directory for generated clips.');
async function create(mode) {
  const c=createCanvas(640,360), g=c.getContext('2d');
  const vp9=mode==='webm', filename=mode+(vp9?'.webm':'.mp4');
  const code=vp9?['-c:v','libvpx-vp9','-crf','32','-b:v','0','-deadline','realtime']:
    ['-c:v','libx264','-crf','26','-preset','fast','-movflags','+faststart'];
  const encoder=spawn('ffmpeg',['-nostdin','-v','error','-n','-f','rawvideo',
    '-pixel_format','rgba','-video_size','640x360','-framerate','10','-i','pipe:0',
    '-an','-threads','2','-g','20','-pix_fmt','yuv420p',...code,join(directory,filename)],
    {stdio:['pipe','inherit','inherit']});
  const ended=once(encoder,'exit');
  for(let i=0;i<50;i++) {
    const offset=mode==='pan'?0:mode==='cancel'?i:Example.travel[i];
    Example.render(g,i,offset);
    if(mode==='loss' && i>=20){
      g.fillStyle='#283344';g.fillRect(302+offset-i-48,185,96,105);
    }
    if(mode==='parallax' && i>=20){
      const patch=g.getImageData(515-i,121,60,60);
      g.putImageData(patch,525-i,121);
    }
    if(!encoder.stdin.write(c.data())) await once(encoder.stdin,'drain');
  }
  encoder.stdin.end();
  if ((await ended)[0]!==0) throw Error('encoding failed for '+filename);
  console.log('Generated',filename);
}
(async()=>{for(const name of ['route','pan','cancel','loss','parallax','webm'])await create(name);})();
