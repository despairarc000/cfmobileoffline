#!/usr/bin/env python3
"""Replay original ARM movement-control bytes with mocked Unity calls.
This tests native branch reachability, not NavMesh behavior or Android gameplay.
"""
import argparse, hashlib, json, math, struct
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R10, UC_ARM_REG_FPEXC, UC_ARM_REG_C1_C0_2
EXPECTED='ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e'
START,END=0xcc94b4,0xcc9668
BOT,AGENT,STACK=0x2000000,0x2001000,0x3008000
CALLS={0xcc5804:'offMeshLink',0xcc58a4:'pathPending',0xcc57b4:'remainingDistance',0xcc568c:'stoppingDistance',0xcc58f4:'pathEndPosition',0xcc9e00:'directionAnimation',0xcc5854:'hasPath',0xcc56dc:'velocity',0x438834:'sqrMagnitude',0x41f964:'randomInt',0x41f90c:'randomFloat',0x431430:'time',0xcc9cec:'newDestination'}
def u32(x):return struct.pack('<I',x)
def fbits(x):return struct.unpack('<I',struct.pack('<f',x))[0]
def replay(binary,*,pending=False,remaining=10.0,stopping=0.0,has_path=True,velocity=0.0,frames=120,act=False,se=False,ammee=True,off_link=False):
 u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.mem_map(0,0x1100000);u.mem_write(0,binary);u.mem_map(BOT,0x2000);u.mem_map(0x3000000,0x10000)
 u.reg_write(UC_ARM_REG_C1_C0_2,0xf<<20);u.reg_write(UC_ARM_REG_FPEXC,1<<30)
 u.mem_write(BOT+0x24,bytes([int(act),int(se)]));u.mem_write(BOT+0x3c,bytes([int(ammee)]));u.mem_write(BOT+0xc,u32(AGENT));u.mem_write(BOT+0x1c,struct.pack('<ff',0.,2.));counts={};now=0.;retry_times=[];current_velocity=0.
 def hook(uc,address,size,user_data):
  if address==END:uc.emu_stop();return
  if address not in CALLS:return
  name=CALLS[address];counts[name]=counts.get(name,0)+1
  if name=='offMeshLink':uc.reg_write(UC_ARM_REG_R0,int(off_link))
  elif name=='newDestination':retry_times.append(now)
  elif name=='pathPending':uc.reg_write(UC_ARM_REG_R0,int(pending))
  elif name=='remainingDistance':uc.reg_write(UC_ARM_REG_R0,fbits(remaining))
  elif name=='stoppingDistance':uc.reg_write(UC_ARM_REG_R0,fbits(stopping))
  elif name=='hasPath':uc.reg_write(UC_ARM_REG_R0,int(has_path))
  elif name in ('pathEndPosition','velocity'):
   uc.mem_write(uc.reg_read(UC_ARM_REG_R0),struct.pack('<fff',current_velocity if name=='velocity' else 10.,0.,0.))
  elif name=='sqrMagnitude':
   v=struct.unpack('<fff',uc.mem_read(uc.reg_read(UC_ARM_REG_R0),12));uc.reg_write(UC_ARM_REG_R0,fbits(sum(x*x for x in v)))
  elif name=='time':uc.reg_write(UC_ARM_REG_R0,fbits(now))
  elif name in ('randomInt','randomFloat'):uc.reg_write(UC_ARM_REG_R0,0)
  uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
 u.hook_add(UC_HOOK_CODE,hook)
 for frame in range(frames):
  now=frame/60.;current_velocity=velocity(frame) if callable(velocity) else velocity;u.reg_write(UC_ARM_REG_R10,BOT);u.reg_write(UC_ARM_REG_SP,STACK);u.emu_start(START,END+4,count=2000)
  if u.reg_read(UC_ARM_REG_PC)!=END:raise RuntimeError('Unexpected control-flow exit')
 return {'frames':frames,'retry_times':retry_times,'mock_duration_seconds':(frames-1)/60.,'calls':counts,'final_run':bool(u.mem_read(BOT+0x14,1)[0]),'final_dao':bool(u.mem_read(BOT+0x15,1)[0])}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('native',type=Path);p.add_argument('--output',type=Path);a=p.parse_args();
 if a.output and (a.output.resolve()==a.native.resolve() or a.output.exists()):raise SystemExit('Output must be a new file distinct from native input')
 b=a.native.read_bytes()
 if hashlib.sha256(b).hexdigest()!=EXPECTED:raise SystemExit('Unsupported native SHA-256; refusing replay')
 cases={
 'blocked_far':dict(remaining=10.,velocity=0.),
 'moving_far':dict(remaining=10.,velocity=1.),
 'no_path_far':dict(remaining=10.,has_path=False,velocity=0.),
 'arrived_zero_velocity':dict(remaining=0.,velocity=0.),
 'arrived_no_path':dict(remaining=0.,has_path=False,velocity=0.),
 'arrived_still_moving':dict(remaining=0.,velocity=1.),
 'pending':dict(pending=True,remaining=10.),
 'unknown_distance':dict(remaining=math.inf,velocity=0.)}
 results={name:replay(b,**kw) for name,kw in cases.items()}
 for name in ['blocked_far','moving_far','no_path_far','unknown_distance']:
  c=results[name]['calls'];assert c.get('newDestination',0)==0 and c.get('velocity',0)==0 and c.get('hasPath',0)==0,name
 for name in ['arrived_zero_velocity','arrived_no_path']:assert results[name]['calls'].get('newDestination',0)>0,name
 assert results['arrived_still_moving']['calls'].get('newDestination',0)==0
 assert results['pending']['calls']=={'pathPending':120}
 result={'native_sha256':EXPECTED,'scope':'Original ARM branch replay with mocked Unity returns; no runtime gameplay claim','cases':results,'assertions':'passed'}
 out=json.dumps(result,indent=2)+'\n';print(out)
 if a.output:
  with a.output.open('x') as f:f.write(out)
if __name__=='__main__':main()
