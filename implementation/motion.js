// Coordinates are analysis pixels. Time is a relative sampling request in ms.
const Motion = (() => {
  const R = 10, D = 24, SIDE = 2 * D + 1, N = (R + 1) ** 2;
  const messages = {
    edge: 'A marked patch left the frame or is too close to an edge.',
    flat: 'This patch has little detail. Choose a corner with contrasting colours.',
    lost: 'The original pattern changed or disappeared.',
    ambiguous: 'Two places look too similar. Choose a more distinctive detail.',
    jump: 'Motion reached the search boundary. Try a steadier section.',
    drift: 'The landmarks moved differently. Check for a turn, zoom or parallax.',
    overlap: 'Keep all three marks on separate features.',
    spread: 'Choose landmarks farther apart, on opposite sides if possible.',
    gap: 'The sample times are incomplete or out of order.',
    frozen: 'The picture appears frozen. Still frames cannot confirm a pause.',
    size: 'The frame size changed or is too small.',
    brief: 'Use at least one second with the same bot visible.',
    decode: 'The browser could not decode this part of the video.',
    clock: 'This browser cannot verify video frame times. Try another browser.',
    timing: 'No matching presentation time. Try a shorter interval or a higher frame rate.',
  };
  const labels = ['Subject', 'Landmark A', 'Landmark B'];
  const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
  const sub = (a, b) => ({x: a.x - b.x, y: a.y - b.y});
  const round = x => Math.round(x * 100) / 100;
  const inside = (p, w, h) => Number.isInteger(p.x) && Number.isInteger(p.y) &&
    p.x >= R && p.x < w - R && p.y >= R && p.y < h - R;

  function gray({data, width:w, height:h}) {
    const a = new Uint8Array(w*h);
    for (let i=0, k=0; i<a.length; i++, k+=4)
      a[i] = (77*data[k] + 150*data[k+1] + 29*data[k+2]) >> 8;
    return {a,w,h};
  }
  function patch({a,w,h}, p) {
    if (!inside(p,w,h)) return {error:'edge'};
    const offsets = [], values = [];
    for (let j=-R; j<=R; j+=2) for (let i=-R; i<=R; i+=2) {
      offsets.push(j*w+i);
      values.push(a[(p.y+j)*w+p.x+i]);
    }
    const mean = values.reduce((s,v)=>s+v,0)/N;
    const centered = values.map(v=>v-mean);
    const norm = Math.sqrt(centered.reduce((s,v)=>s+v*v,0));
    if (norm < 10*Math.sqrt(N)) return {error:'flat'};
    return {offsets:Int32Array.from(offsets), unit:Float64Array.from(centered, v=>v/norm)};
  }

  // Compare to the first patch every time. Never learn a replacement after occlusion.
  function find({a,w,h}, {offsets,unit}, center) {
    const scores = new Float32Array(SIDE*SIDE).fill(-1);
    let best = -1, point;
    for (let dy=-D;dy<=D;dy++) for (let dx=-D;dx<=D;dx++) {
      const x = center.x+dx, y = center.y+dy;
      if (x<R || x>=w-R || y<R || y>=h-R) continue;
      const start = y*w+x;
      let sum=0, sum2=0, dot=0;
      for (let k=0;k<N;k++) {
        const v = a[start+offsets[k]];
        sum+=v; sum2+=v*v; dot+=v*unit[k];
      }
      const variance = sum2 - sum*sum/N;
      if (variance < N*36) continue;
      const score = dot / Math.sqrt(variance);
      scores[(dy+D)*SIDE+dx+D] = score;
      if (score>best) { best=score; point={x,y}; }
    }
    if (best < 0.80) return {error:'lost'};
    const bx=point.x-center.x, by=point.y-center.y;
    if (Math.max(Math.abs(bx), Math.abs(by))===D) return {error:'jump'};
    for (let i=0;i<scores.length;i++) {
      if (scores[i] < best-0.08) continue;
      const x = i%SIDE-D-bx, y = Math.floor(i/SIDE)-D-by;
      if (x*x+y*y >= 36) return {error:'ambiguous'};
    }
    return {point,score:best};
  }

  function separation(points,w) {
    for (let i=0;i<points.length;i++) for(let j=0;j<i;j++)
      if(dist(points[i],points[j])<2*R+4) return 'overlap';
    return points.length===3 && dist(points[1],points[2])<Math.max(60,w*0.23) ? 'spread' : null;
  }
  function mark(frame, points, p) {
    const problem = separation([...points,p],frame.w);
    if (problem) return problem;
    const template = patch(frame,p);
    return template.error || find(frame,template,p).error || null;
  }

  class Track {
    constructor(frame, points) {
      this.w=frame.w; this.h=frame.h;
      this.origin=points.map(p=>({x:p.x,y:p.y}));
      this.rows=[]; this.prev=frame.a; this.changed=0; this.templates=[];
      if (frame.w<100 || frame.h<80 || frame.a.length!==frame.w*frame.h ||
          points.length!==3) { this.stop('size',0); return; }
      for(let i=0;i<3;i++) {
        const problem=mark(frame,points.slice(0,i),points[i]);
        if (problem) { this.stop(problem,0,i); return; }
        this.templates.push(patch(frame,points[i]));
      }
      this.rows.push({ms:0,points:this.origin,raw:{x:0,y:0},relative:{x:0,y:0},
        background:{x:0,y:0},errorPx:0,match:1});
    }
    stop(code,ms,index) {
      if (!this.problem) this.problem={code,ms,where:labels[index] || 'Clip'};
      return false;
    }
    add(frame,ms) {
      if(this.problem) return false;
      const last=this.rows.at(-1);
      if(!Number.isInteger(ms)||ms<=last.ms||ms-last.ms>150) return this.stop('gap',ms);
      if(frame.w!==this.w || frame.h!==this.h || frame.a.length!==this.w*this.h)
        return this.stop('size',ms);
      let change=0;
      for (let i=0;i<this.prev.length;i+=5)
        if (Math.abs(frame.a[i]-this.prev[i])>4) change++;
      if (change > this.prev.length/5000) this.changed=ms;
      if (ms-this.changed>=600) return this.stop('frozen',ms);
      this.prev=frame.a;
      const points=[], quality=[];
      for (let i=0;i<3;i++) {
        const m=find(frame,this.templates[i],last.points[i]);
        if(m.error) return this.stop(m.error,ms,i);
        points.push(m.point); quality.push(m.score);
      }
      const problem=separation(points,this.w);
      if(problem) return this.stop(problem,ms);
      const [raw,a,b]=points.map((p,i)=>sub(p,this.origin[i]));
      const errorPx=dist(a,b);
      if(errorPx>3) return this.stop('drift',ms);
      const background={x:(a.x+b.x)/2,y:(a.y+b.y)/2};
      this.rows.push({ms,points,raw,relative:sub(raw,background),background,
        errorPx,match:Math.min(...quality)});
      return true;
    }
  }

  function longestQuiet(rows) {
    let best=0;
    for(let i=0;i<rows.length;i++) {
      let left=Infinity,right=-Infinity,top=Infinity,bottom=-Infinity;
      for(let j=i;j<rows.length;j++) {
        const {x,y}=rows[j].relative;
        left=Math.min(x,left);right=Math.max(x,right);
        top=Math.min(y,top);bottom=Math.max(y,bottom);
        if(Math.hypot(right-left,bottom-top)>3) break;
        best=Math.max(best,rows[j].ms-rows[i].ms);
      }
    }
    return best>=600?best:null;
  }

  function report(track, source, context={}) {
    const demo=source==='demo';
    const build=demo?'synthetic':['normal','stationary'].includes(context.build)?context.build:'unknown';
    const mode=!demo && context.tdm===true?'TDM':'unknown';
    const reviewed=!demo && context.reviewed===true;
    const rows=track.rows, end=rows.at(-1)?.ms ?? 0;
    const problem=track.problem || (end<1000 ? {code:'brief',ms:end,where:'Clip'} : null);
    const observed=!demo && build==='normal' && mode==='TDM' && reviewed;
    const measure=key=>rows.map(r=>Math.hypot(r[key].x,r[key].y));
    const relative=measure('relative');
    const max=Math.max(0,...relative);
    const result=problem?'inconclusive':!demo&&!observed?'review-only':
      max>=8?'visible-shift':max<=3?'little-shift':'inconclusive';
    return {
      format:'visible-motion/1',source:demo?'generated-example':'local-video',
      context:{build,mode,reviewed}, result, problem,
      limit:'Apparent image motion only. Build and continuity are viewer reports. No engine or actor identity, world units, intent, route, cause or release is established.',
      frame:[track.w,track.h], time:'requested offset in ms', unit:'analysis pixels',
      summary:problem?null:{
        rawPeak:round(Math.max(...measure('raw'))), peak:round(max),
        final:round(relative.at(-1)), quietMs:longestQuiet(rows),
        referenceSpread:round(Math.max(...rows.map(r=>r.errorPx))),
        lowestCorrelation:round(Math.min(...rows.map(r=>r.match)))
      },
      samples:rows.map(({ms,decodedMs,raw,relative,background,errorPx,match})=>({
        ms,decodedMs,raw:[raw.x,raw.y],relative:[relative.x,relative.y],
        background:[background.x,background.y],spread:round(errorPx),correlation:round(match)
      }))
    };
  }
  return {Track,gray,mark,messages,report,labels};
})();
if (typeof module !== 'undefined') module.exports=Motion;
