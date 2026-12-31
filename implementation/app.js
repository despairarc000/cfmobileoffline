(() => {
  'use strict';
  const $=id=>document.getElementById(id);
  const stage=$('stage'), view=stage.getContext('2d');
  const work=document.createElement('canvas'), pen=work.getContext('2d',{willReadFrequently:true});
  const labels=['Tap a distinctive detail on the bot.','Tap a fixed map corner for A.',
    'Tap a second, well-separated corner for B.','Three marks set. Run the check.'];
  let source, clip, result, track, marks=[], frames=[], start=0, index=0;
  let phase='demo', serial=0, playing=false, timer, busy=false, pending=null;
  const show=(id,on)=>{$(id).hidden=!on;};
  const put=(id,v)=>{$(id).textContent=v;};
  const sec=ms=>(ms/1000).toFixed(1)+' s';
  const px=n=>Number(n.toFixed(1))+' px';
  const report=()=>Motion.report(track,source,{
    build:$('build').value,tdm:$('tdm').checked,reviewed:$('reviewed').checked});
  const read=()=>Motion.gray(pen.getImageData(0,0,work.width,work.height));
  function size(w,h) {
    stage.width=work.width=w;
    stage.height=work.height=h;
    stage.style.width='100%';
    stage.style.maxWidth='min(100%, '+(47*w/h)+'vh)';
  }
  function notice(message='') {
    put('error',message);show('error',!!message);
  }
  function paint(points) {
    view.drawImage(work,0,0);
    for (const [i,{x,y}] of points.entries()) {
      const color=i===0?'#63ffce':'#ffce77';
      view.save();
      for (const [stroke,width] of [['#082236',5],[color,2.5]]) {
        view.strokeStyle=stroke;view.lineWidth=width;
        view.beginPath();
        if(!i)view.arc(x,y,18,0,2*Math.PI);
        else view.roundRect(x-15,y-15,30,30,3);
        view.stroke();
      }
      const cy=y<52?y+35:y-35, cx=Math.max(17,Math.min(work.width-17,x));
      view.fillStyle=color;view.beginPath();view.arc(cx,cy,13,0,2*Math.PI);
      view.fill();view.textAlign='center';view.textBaseline='middle';
      view.font='bold 17px system-ui';view.fillStyle='#102331';
      view.fillText(['1','A','B'][i],cx,cy);
      view.restore();
    }
  }
  function plot() {
    if(!result?.summary)return;
    const c=$('chart'), g=c.getContext('2d'), w=c.clientWidth,h=c.clientHeight;
    const scale=Math.min(2,devicePixelRatio||1);
    c.width=Math.round(w*scale);c.height=Math.round(h*scale);g.scale(scale,scale);
    const samples=result.samples, m=samples.length-1;
    const ceiling=Math.max(10,Math.ceil(Math.max(result.summary.peak,result.summary.rawPeak)/20)*20);
    const x=i=>36+(w-50)*i/m,y=n=>h-26-n*(h-40)/ceiling;
    const line=(a,b,color,width=1)=>{
      g.beginPath();g.moveTo(...a);g.lineTo(...b);g.strokeStyle=color;g.lineWidth=width;g.stroke();
    };
    g.font='12px system-ui';g.fillStyle='#506774';
    for(const value of [0,ceiling/2,ceiling]){
      line([36,y(value)],[w-14,y(value)],'#dce5e5');
      g.fillText(String(value),2,y(value)+4);
    }
    g.textAlign='center';
    for(const i of [0,Math.round(m/2),m])g.fillText(sec(samples[i].ms),Math.min(x(i),w-20),h-5);
    line([x(index),14],[x(index),y(0)],'#738791');
    for(const [key,color,dash] of [['raw','#b56511',[5,4]],['relative','#007764',[]]]){
      g.strokeStyle=color;g.lineWidth=2.5;g.lineJoin='round';g.setLineDash(dash);g.beginPath();
      samples.forEach((s,i)=>g.lineTo(x(i),y(Math.hypot(...s[key]))));
      g.stroke();g.setLineDash([]);g.fillStyle=color;g.beginPath();
      g.arc(x(index),y(Math.hypot(...samples[index][key])),4.5,0,2*Math.PI);g.fill();
    }
  }

  function results() {
    const done=!!result;
    show('metrics',!!result?.summary);
    show('plot',!!result?.summary);
    show('output',done);
    put('tier',source==='demo'?'Example results':done?'Visible evidence only':'Local video');
    put('samples',done?result.samples.length+' samples':'');
    if(!done) {
      put('status','Ready for a short clip');
      put('finding','Select three marks to compare the subject with the nearby scenery. The check samples up to five seconds, starting at the selected time.');
      return;
    }
    const d=result.summary, e=result.problem;
    const names={'visible-shift':'Visible shift','little-shift':'Little relative motion',
      'review-only':'Measurements only','inconclusive':'Inconclusive'};
    put('status',names[result.result]);
    let why;
    if(e)why=e.where+' at '+sec(e.ms)+'. '+Motion.messages[e.code]+' No full-interval finding.';
    else if(source==='demo')why='The cart reaches the barrier, pauses and turns back. The camera keeps panning during the pause.';
    else if(result.result==='review-only')why=result.context.build==='stationary'?
      'The stationary test build cannot represent normal movement.':
      'Verify the build, mode and all three markers below the preview before interpreting this as ordinary team movement.';
    else if(result.result==='visible-shift')why='The subject shifted relative to the selected scenery. Check whether animation or perspective could explain it.';
    else if(result.result==='little-shift')why='The subject stayed close to its initial image position after camera correction. A stall or its cause is unconfirmed.';
    else why='The shift falls between the two thresholds. No confident classification.';
    put('finding',why);
    if(!d)return;
    put('peak',px(d.peak));put('raw',px(d.rawPeak));put('end',px(d.final));
    put('quiet',d.quietMs===null?'Under 0.6 s':sec(d.quietMs));
    put('scale','Distance from start in a '+work.width+' × '+work.height+' frame. '+
      (d.referenceSpread?'Landmark shifts differed by up to '+px(d.referenceSpread)+'.':'Both landmarks shifted together.'));
    plot();
  }

  function pause() {
    playing=false;clearTimeout(timer);
    $('play').classList.remove('playing');$('play').setAttribute('aria-label','Play samples');
  }
  function clear() {
    ++serial;pause();clip?.close();clip=null;
    result=track=null;marks=[];frames=[];index=start=0;pending=null;busy=false;
    $('build').value='unknown';$('tdm').checked=$('reviewed').checked=false;
    $('file').value='';notice();$('seek').value=0;
    $('play').disabled=false;$('seek').disabled=false;$('open').disabled=false;
  }
  function ui(next) {
    phase=next;
    const pick=next==='pick', scan=next==='scan', local=source!=='demo';
    show('demo',local);show('setup',pick||scan);show('context',local&&next==='review');
    show('nudge',pick);
    $('back').disabled=start===0;
    $('forward').disabled=!clip || start>=clip.last;
    $('message').classList.remove('warning');
    show('rescan',local&&next==='review');show('play',!pick&&!scan&&next!=='load');
    put('source',!local?'Approach and return':pick?'Choose the start':scan?'Checking motion':'Local clip');
    put('quality',!local?'Example':scan?'Analysing':pick?'Mark 3 points':'Review');
    stage.classList.toggle('pick',pick);
    $('seek').disabled=scan||next==='load';
    for(const id of ['reset','undo'])$(id).disabled=!pick||!marks.length;
    $('scan').disabled=!pick||marks.length!==3;
    document.querySelectorAll('.tags span').forEach((el,i)=>el.classList.toggle('marked',i<marks.length));
    if(pick)put('message',labels[marks.length]+' Changing the start clears the marks.');
  }
  function time(now,max) {put('time',sec(now)+' / '+sec(max));}
  function position(i) {
    index=i;$('seek').value=i;
    const row=track.rows[i];
    if(!row)return;
    time(row.ms,track.rows.at(-1).ms);
    const e=result.problem;
    $('message').classList.toggle('warning',!!e);
    put('message',e?'Tracking stopped at '+sec(e.ms)+'. '+Motion.messages[e.code]:
      'From the start, the subject shifted '+px(Math.hypot(row.relative.x,row.relative.y))+
      ' relative to A and B and '+px(Math.hypot(row.raw.x,row.raw.y))+' on screen.');
    plot();
  }
  // Keep review copies compressed. Only original decoded pixels go to the tracker.
  async function review(i) {
    const token=serial;
    if(source==='demo') Example.render(pen,i);
    else {
      const bitmap=await createImageBitmap(frames[i]);
      if(token!==serial){bitmap.close();return;}
      pen.drawImage(bitmap,0,0);bitmap.close();
    }
    paint(track.rows[i].points);position(i);
  }
  function fail(e) {
    const why=Motion.messages[e.message]||Motion.messages.decode;
    demo();notice(why+' The example is shown instead.');
  }
  async function seek(i) {
    if(busy){pending=i;return;}
    const token=serial;
    busy=true;
    try {
      if(phase==='pick') {
        marks=[];start=i*100;ui('pick');
        await clip.read(pen,start);
        if(token!==serial)return;
        paint([]);time(start,clip.last);
      }else await review(i);
    }catch(e){if(token===serial) fail(e);}
    finally{
      if(token===serial){
        busy=false;
        if(pending!==null){const n=pending;pending=null;seek(n);}
      }
    }
  }
  function demo() {
    clear();source='demo';size(640,360);
    for(let i=0;i<Example.travel.length;i++) {
      Example.render(pen,i);
      if(!i) track=new Motion.Track(read(),Example.marks);
      else if(!track.add(read(),i*100))break;
    }
    ui('review');$('seek').max=track.rows.length-1;
    result=report();results();seek(0);
  }

  async function open(file) {
    clear();source='video';const token=serial;ui('load');
    view.clearRect(0,0,stage.width,stage.height);put('message','Reading the local clip…');results();
    try{
      clip=new LocalClip(file);await clip.open();
      if(token!==serial)return;
      size(clip.w,clip.h);
      $('seek').max=Math.floor(clip.last/100);
      ui('pick');await seek(0);
    }catch(e){if(token===serial)fail(e);}
  }

  async function scan() {
    if(busy||phase!=='pick'||marks.length!==3)return;
    const token=serial, duration=Math.min(5000,clip.last-start);
    if(duration<1000){notice('Select a start with at least one second remaining.');return;}
    notice();ui('scan');track=null;frames=[];
    const local=clip;
    const firstStamp=local.stamp;
    try {
      for(let ms=0;ms<=duration;ms+=100) {
        if(ms)await local.read(pen,start+ms);
        if(token!==serial)return;
        const frame=read();
        if(!ms)track=new Motion.Track(frame,marks);
        else if(!track.add(frame,ms))break;
        if(track.problem)break;
        track.rows.at(-1).decodedMs=Math.round((local.stamp-firstStamp)*1000)/1000;
        const blob=await new Promise(resolve=>work.toBlob(resolve,'image/jpeg',0.92));
        if(token!==serial)return;
        if(!blob)throw Error('decode');
        frames.push(blob);
        paint(track.rows.at(-1).points);
        time(ms,duration);put('message','Checking landmarks and subject at '+sec(ms)+'…');
      }
    }catch(e){
      if(token!==serial)return;
      if(!track||!frames.length){fail(e);return;}
      track.rows.length=frames.length;
      track.stop(e.message==='timing'?'timing':'decode',frames.length*100);
    }
    if(!frames.length){notice('Select more distinctive points.');ui('pick');return;}
    $('reviewed').checked=false;
    index=0;ui('review');$('seek').max=track.rows.length-1;
    result=report();results();await seek(track.problem?track.rows.length-1:0);
    $('play').disabled=track.rows.length<2;
  }

  $('stage').addEventListener('click',e=>{
    if(phase!=='pick'||busy||marks.length===3)return;
    const r=stage.getBoundingClientRect();
    const p={x:Math.floor((e.clientX-r.left)*work.width/r.width),
      y:Math.floor((e.clientY-r.top)*work.height/r.height)};
    const code=Motion.mark(read(),marks,p);
    if(code){notice(Motion.messages[code]);return;}
    notice();marks.push(p);paint(marks);ui('pick');
  });
  for(const id of ['reset','undo'])$(id).onclick=()=>{
    if(busy)return;
    marks.length=id==='undo'?Math.max(0,marks.length-1):0;
    notice();paint(marks);ui('pick');
  };
  $('open').onclick=() => {pause();$('file').click();};
  $('file').onchange=e=>{const file=e.target.files[0];if(file)open(file);};
  $('demo').onclick=$('close').onclick=demo;
  $('seek').oninput=()=>{pause();notice();seek(Number($('seek').value));};
  for (const [id,change] of [['back',-1],['forward',1]]) {
    $(id).onclick=()=>{
      if(phase!=='pick')return;
      $('seek').value=Number($('seek').value)+change;
      $('seek').oninput();
    };
  }
  $('scan').onclick=scan;
  $('again').onclick=()=>{
    ++serial;pending=null;busy=false;pause();frames=[];result=track=null;
    marks=[];$('reviewed').checked=false;results();
    $('seek').max=clip.last/100;$('seek').value=start/100;
    ui('pick');seek(start/100);
  };
  $('play').onclick=()=>{
    if(playing){pause();return;}
    if(busy)return;
    const token=serial;
    playing=true;$('play').classList.add('playing');$('play').setAttribute('aria-label','Pause samples');
    let i=index>=track.rows.length-1?0:index+1;
    async function tick(){
      if(!playing || token!==serial)return;
      await seek(i);
      if(!playing || token!==serial)return;
      if(++i>=track.rows.length)pause();
      else timer=setTimeout(tick,100);
    }
    tick();
  };
  for(const id of ['build','tdm','reviewed'])$(id).onchange=()=>{
    if(phase==='review'&&source==='video'){result=report();results();}
  };
  $('save').onclick=()=>{
    if(!result)return;
    const body=JSON.stringify(result,null,2);
    const url=URL.createObjectURL(new Blob([body],{type:'application/json'}));
    const a=document.createElement('a');
    a.href=url;a.download=source==='demo'?'example-motion.json':'visible-motion.json';
    document.body.append(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),1500);
  };
  window.addEventListener('resize',plot);
  demo();
})();
