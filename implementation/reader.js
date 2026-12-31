// A muted, paused local file. Seek targets are sample requests, not engine timestamps.
class LocalClip {
  constructor(file) {
    this.video=document.createElement('video');
    this.video.muted=true;
    this.video.playsInline=true;
    this.video.preload='auto';
    this.url=URL.createObjectURL(file);
  }
  wait(event,action) {
    const v=this.video;
    return new Promise((resolve,reject)=>{
      const finish=ok=>{
        clearTimeout(timer);
        v.removeEventListener(event,success);
        v.removeEventListener('error',fail);
        if (this.cancel===fail) this.cancel=null;
        ok?resolve():reject(new Error('decode'));
      };
      const success=()=>finish(true),fail=()=>finish(false);
      this.cancel=fail;
      const timer=setTimeout(fail,8000);
      v.addEventListener('error',fail);
      v.addEventListener(event,success);
      try {action();} catch {fail();}
    });
  }
  async open() {
    const v=this.video;
    await this.wait('loadeddata',()=>{v.src=this.url;v.load();});
    if(!v.requestVideoFrameCallback)throw Error('clock');
    if(!Number.isFinite(v.duration) || !v.videoWidth || !v.videoHeight) throw Error('decode');
    const ratio=Math.min(1,640/Math.max(v.videoWidth,v.videoHeight));
    this.w=Math.round(v.videoWidth*ratio);
    this.h=Math.round(v.videoHeight*ratio);
    if(this.w<100||this.h<80)throw Error('size');
    this.last=Math.floor((v.duration*1000-6)/100)*100;
    if(this.last<1000)throw Error('brief');
  }
  async present(target) {
    const v=this.video;
    let id,timeout;
    const seen=new Promise(resolve=>{
      const frame=(_,meta)=>{
        const stamp=meta.mediaTime*1000;
        // A callback queued before this seek may still describe the previous frame.
        if(stamp>=target-95 && stamp<=target+2)resolve(stamp);
        else id=v.requestVideoFrameCallback(frame);
      };
      id=v.requestVideoFrameCallback(frame);
    });
    try {
      await this.wait('seeked',()=>{v.currentTime=target/1000;});
      // Budget starts after the seek. Large video files can seek slowly.
      return await Promise.race([seen,new Promise(resolve=>{
        timeout=setTimeout(()=>resolve(null),650);
      })]);
    } finally {
      clearTimeout(timeout);
      v.cancelVideoFrameCallback(id);
    }
  }
  async read(g,ms) {
    const v=this.video;
    if(ms<0 || ms>this.last || !this.url)throw Error('decode');
    // Seek just inside the interval so rounding cannot select its preceding frame.
    const target=ms+5;
    if(this.request!==ms){
      this.stamp=await this.present(target);
      if(this.stamp===null && this.url)this.stamp=await this.present(target+1);
      if(!this.url || this.stamp===null)throw Error('timing');
      this.request=ms;
    }
    if(v.readyState<2 || Math.abs(v.currentTime*1000-target)>60)throw Error('decode');
    if(!this.url)throw Error('decode');
    g.drawImage(v,0,0,this.w,this.h);
    return this.stamp;
  }
  close() {
    if(this.cancel)this.cancel();
    this.video.pause();
    this.video.removeAttribute('src');
    this.video.load();
    if(this.url) URL.revokeObjectURL(this.url);
    this.url=null;
  }
}
