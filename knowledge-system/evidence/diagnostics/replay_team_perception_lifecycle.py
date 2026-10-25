#!/usr/bin/env python3
"""Read-only original ARM replay. Mock Unity perception/API boundaries; never patch an APK."""
import argparse,hashlib,io,json,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_CODE
import unicorn.arm_const as ar
from fdis_e4_scan_trace import CompletedScanTrace, SCAN_EXIT_KINDS
SHA='ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e'
W=lambda v:struct.pack('<I',v&0xffffffff)
class Replay:
 def __init__(self,data,base=0):
  self.base=base;self.u=Uc(UC_ARCH_ARM,UC_MODE_ARM);self.u.mem_map(base,0x1100000)
  for seg in ELFFile(io.BytesIO(data)).iter_segments():
   if seg['p_type']=='PT_LOAD':self.u.mem_write(base+seg['p_vaddr'],seg.data())
  # Apply the loader's local RELATIVE relocations before executing original GOT loads.
  for sec in ELFFile(io.BytesIO(data)).iter_sections():
   if sec['sh_type']=='SHT_REL':
    for rel in sec.iter_relocations():
     if rel['r_info_type']==23:
      address=base+rel['r_offset'];value=struct.unpack('<I',self.u.mem_read(address,4))[0];self.u.mem_write(address,W(value+base))
  self.u.mem_map(0x2000000,0x40000);self.u.mem_map(0x3000000,0x10000)
  self.u.reg_write(ar.UC_ARM_REG_C1_C0_2,0xf<<20);self.u.reg_write(ar.UC_ARM_REG_FPEXC,1<<30)
  self.fd=0x2000000;self.array=0x2001000;self.player=0x2008000;self.ph=0x2009000;self.bot=0x2010000;self.it=0x2011000;self.cess=0x2012000;self.queries=[];self.visible=set();self.hp={};self.calls=[];self.scan_trace=CompletedScanTrace()
  self.put(self.fd+0x14,self.array);self.put(self.fd+0x20,self.player);self.put(self.fd+0x28,self.ph);self.put(self.ph+0x10,100);self.put(self.bot+0x48,self.cess)
  self.u.hook_add(UC_HOOK_CODE,self.hook)
 def put(self,a,v):self.u.mem_write(a,W(v))
 def get(self,a):return struct.unpack('<I',self.u.mem_read(a,4))[0]
 def flags(self):return list(bytes(self.u.mem_read(self.fd+0x1c,2)))
 def setup(self,hps,visible=(),old=(1,0),player_check=False,player_hp=100,player_over=0):
  self.put(self.array+0xc,len(hps));self.hp={}
  for i,hp in enumerate(hps):
   go=0x2002000+i*0x100;health=0x2020000+i*0x100;self.put(self.array+0x10+4*i,go);self.put(health+0xc,hp);self.hp[go]=health
  self.visible={self.player if i=='player' else 0x2002000+i*0x100 for i in visible}
  self.u.mem_write(self.fd+0x1c,bytes(old));self.put(self.fd+0xc,0x200f000);self.u.mem_write(self.fd+0x24,bytes([int(player_check)]));self.put(self.ph+0x10,player_hp);self.u.mem_write(self.ph+0x39,bytes([player_over]))
 def hook(self,u,address,size,unused):
  a=address-self.base
  if a in SCAN_EXIT_KINDS:
   self.scan_trace.observe(a,self.flags(),self.get(self.fd+0xc))
   return
  if a not in (0x25d980,0x9fda94,0x6a9728,0x25da5c,0x25da80,0x25da30):return
  self.calls.append(a)
  if a in (0x25da5c,0x25da80,0x25da30):raise AssertionError('Unexpected managed exception '+hex(a))
  r0=u.reg_read(ar.UC_ARM_REG_R0);r1=u.reg_read(ar.UC_ARM_REG_R1);result=0
  if a==0x9fda94:self.queries.append(r1);result=int(r1 in self.visible)
  elif a==0x6a9728:result=self.hp[r0]
  for reg in (ar.UC_ARM_REG_R1,ar.UC_ARM_REG_R2,ar.UC_ARM_REG_R3,ar.UC_ARM_REG_R12):u.reg_write(reg,0xdeadbeef)
  for i in range(8):u.reg_write(getattr(ar,'UC_ARM_REG_D'+str(i)),0x4000000000000000)
  u.reg_write(ar.UC_ARM_REG_R0,result);u.reg_write(ar.UC_ARM_REG_PC,u.reg_read(ar.UC_ARM_REG_LR))
 def run(self,rva,arg):
  self.scan_trace.reset()
  u=self.u;u.reg_write(ar.UC_ARM_REG_R0,arg);u.reg_write(ar.UC_ARM_REG_SP,0x3008000);u.reg_write(ar.UC_ARM_REG_LR,self.base+0x10ff000)
  try:u.emu_start(self.base+rva,self.base+0x10ff000,count=100000)
  except Exception as ex:raise RuntimeError((hex(self.base),hex(rva),hex(u.reg_read(ar.UC_ARM_REG_PC)))) from ex
  assert u.reg_read(ar.UC_ARM_REG_PC)==self.base+0x10ff000
  assert u.reg_read(ar.UC_ARM_REG_SP)==0x3008000
  if rva in (0x9fd8d0,0x9fd778):self.scan_trace.finish()
  elif self.scan_trace.count:raise AssertionError('unexpected fdis.cha exit in non-scan run')
  return u.reg_read(ar.UC_ARM_REG_R0)
def execute(data):
 if hashlib.sha256(data).hexdigest()!=SHA:raise ValueError('Unsupported original native SHA-256')
 results=[]
 cases=[('empty_retains_bot_flags',[],[],(1,0),True,100,0,(1,0),[]),('empty_retains_player_flags',[],['player'],(0,1),True,100,0,(0,1),[]),('empty_preserves_clear',[],[],(0,0),True,100,0,(0,0),[]),('miss_clears_flags_keeps_pointer',[100],[],(1,0),False,100,0,(0,0),[0]),('first_visible_bot_wins',[100,100],[0,1,'player'],(0,1),True,100,0,(1,0),[0]),('later_visible_bot',[100,100],[1],(1,0),False,100,0,(1,0),[0,1]),('player_checked_after_bot_miss',[100],['player'],(1,0),True,100,0,(0,1),[0,'player']),('player_preempts_later_bot',[100,100],[1,'player'],(1,0),True,100,0,(0,1),[0,'player']),('dead_visible_bot_does_not_win',[0,100],[0,1],(0,1),False,100,0,(1,0),[0,1]),('zero_player_hp_still_passes',[100],['player'],(1,0),True,0,0,(0,1),[0,'player']),('negative_player_hp_rejected',[100],['player'],(0,1),True,-1,0,(0,0),[0,'player']),('player_over_rejected',[100],['player'],(0,1),True,100,1,(0,0),[0,'player']),('player_gate_disabled',[100],['player'],(0,1),False,100,0,(0,0),[0]),('player_rechecked_per_failed_bot',[100,100],[],(0,1),True,100,0,(0,0),[0,'player',1,'player'])]
 expected_exit={
  'empty_retains_bot_flags':'no_acceptance',
  'empty_retains_player_flags':'no_acceptance',
  'empty_preserves_clear':'no_acceptance',
  'miss_clears_flags_keeps_pointer':'no_acceptance',
  'first_visible_bot_wins':'bot_accepted',
  'later_visible_bot':'bot_accepted',
  'player_checked_after_bot_miss':'player_accepted',
  'player_preempts_later_bot':'player_accepted',
  'dead_visible_bot_does_not_win':'bot_accepted',
  'zero_player_hp_still_passes':'player_accepted',
  'negative_player_hp_rejected':'no_acceptance',
  'player_over_rejected':'no_acceptance',
  'player_gate_disabled':'no_acceptance',
  'player_rechecked_per_failed_bot':'no_acceptance',
 }
 assert set(expected_exit)=={case[0] for case in cases}
 for base in (0,0x40000000):
  for name,hps,vis,old,check,php,over,expected,queries in cases:
   e=Replay(data,base);e.setup(hps,vis,old,check,php,over);e.run(0x9fd8d0,e.fd)
   assert tuple(e.flags())==expected,(name,e.flags())
   eq=[e.player if i=='player' else 0x2002000+i*0x100 for i in queries];assert e.queries==eq,(name,e.queries,eq)
   pointer=e.get(e.fd+0xc)
   if expected==(0,0) or not hps:assert pointer==0x200f000
   elif expected==(0,1):assert pointer==e.player
   else:assert pointer in e.visible and e.hp.get(pointer)
   exit_event=e.scan_trace.finish()
   assert exit_event['event']==expected_exit[name],(name,exit_event)
   assert exit_event['cached_flags']==e.flags(),(name,exit_event)
   assert exit_event['cached_target_pointer']==pointer,(name,exit_event)
   results.append({'case':name,'load_bias':hex(base),'flags':e.flags(),'visibility_queries':len(e.queries),'scan_exit':exit_event['event'],'exit_rva':exit_event['exit_rva'],'pass':True})
  e=Replay(data,base);e.put(e.it+8,1);e.put(e.it+0x10,e.bot);e.u.mem_write(e.bot+0x30,b'\1');e.u.mem_write(e.cess+0x1c,b'\1');e.put(e.cess+0x18,e.player)
  assert e.run(0xcf8274,e.it)==0;assert e.u.mem_read(e.bot+0x30,1)==b'\0';assert e.u.mem_read(e.cess+0x1c,1)==b'\0';assert e.get(e.cess+0x18)==0
  results.append({'case':'s1_resume_clears_wander_and_aim_without_health_or_mode_gate','load_bias':hex(base),'pass':True})
  e=Replay(data,base);e.put(e.it+8,1);e.put(e.it+0x10,e.bot);e.u.mem_write(e.bot+0x78,b'\1');assert e.run(0xcf77ec,e.it)==0;assert e.u.mem_read(e.bot+0x78,1)==b'\0'
  results.append({'case':'jus_resume_only_releases_effect_cooldown','load_bias':hex(base),'pass':True})
 return {'date':'2026-10-21','evidence':'original ARM execution with mocked Unity visibility and metadata/component APIs; not Android gameplay','original_native_sha256':SHA,'case_count':len(results),'all_passed':True,'cases':results,'limitations':['Original cha executed in full and exactly one return site is required for each scan; CanSeePlayer1 mocked, so physics/raycast/occlusion behavior is not established.','Iterator resume tests start in state1; Unity scheduling, cancellation and scene lifetimes are not simulated.','No native or APK mutation; no phone test.']}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('original',type=Path);p.add_argument('--output',type=Path);a=p.parse_args();result=execute(a.original.read_bytes())
 if a.output:
  with a.output.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
 print(json.dumps({'case_count':result['case_count'],'all_passed':result['all_passed']},indent=2))
