"""Build an original callable ARM32 ELF and a distinct synthetic caller, never game inputs."""
import argparse,hashlib,os,shutil,subprocess
from pathlib import Path
here=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('--zig',type=Path,required=True);parser.add_argument('--adapter',type=Path,required=True)
parser.add_argument('--out',type=Path,required=True);parser.add_argument('--cache',type=Path)
a=parser.parse_args();zig=a.zig.resolve();adapter=a.adapter.resolve();out=a.out.resolve()
assert subprocess.check_output([str(zig),'version'],text=True).strip()=='0.14.1'
pins={
 'phase4_policy.c':'74bd014b08a659003fcaf614032d15e0968a613d558f4b60c8117da57a89dcb2',
 'phase4_policy.h':'fba36d40f2d62401292bd31be33bf5683fdea3a8c23f730126776f5792e375ae',
 'phase4_observation_bridge.c':'645907ae5e5a98bccbf884793b922db66ae63f1f3e4f27cad40cceca8b5130c9',
 'phase4_observation_bridge.h':'7367bd85309f56e9acb9e28159da5ef0092ddc73863f67c9227ed68f0a387560',
 'producer_fixture.js':'3005093f84010dbc9fa69d50899259395e4ff98078c6a4a23ab3fcd49ee06b7f',
 'python_reference_trace.json':'caf75d20cab8a5b53d54170444fa2c4054eed247348dc2e26850f7a874481e96',
 'arm_probe.c':'32e4fb6cb79eeafa0d647d17e01bbf1a20bf47889af2e5f83270e6104b9ae55e',
 'freestanding_support.c':'430c61da594c36b416c89815030055c1d1a4f1ccc07d1a8a1d10f8307aef5382',
 'original_scan_adapter.js':'2402e34f590813989d9241859d9b93fa5f274b1db558731ebac6c13fc551927c',
}
files={n:here/n for n in pins if n!='original_scan_adapter.js'};files['original_scan_adapter.js']=adapter
for n,h in pins.items():assert hashlib.sha256(files[n].read_bytes()).hexdigest()==h,n
for n in ['phase4_callable_abi.h','phase4_callable_abi.c','exports.map','callable_caller.c','caller.ld','run_callable.py','freestanding/string.h']:
    files[n]=here/n
out.mkdir(parents=True)
for n,f in files.items():
    dest=out/n;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,dest)
env=os.environ.copy();env['ZIG_GLOBAL_CACHE_DIR']=str(a.cache.resolve() if a.cache else out/'cache-global')
env['ZIG_LOCAL_CACHE_DIR']=str(out/'cache-local')
target=['-target','arm-freestanding-eabi','-mcpu=cortex_a9','-marm','-mfloat-abi=soft']
common=['-mno-unaligned-access','-ffreestanding','-fno-builtin','-fno-stack-protector','-fno-unwind-tables','-fno-asynchronous-unwind-tables','-ffunction-sections','-fdata-sections','-fstack-usage','-Os','-std=c11','-Wall','-Wextra','-Wpedantic','-Werror','-I','freestanding']
def cc(args):subprocess.run([str(zig),'cc',*args],cwd=out,env=env,check=True)
objs=[]
for n in ['phase4_policy','phase4_observation_bridge','freestanding_support','phase4_callable_abi']:
    cc(target+common+['-fPIC','-fvisibility=hidden','-c',n+'.c','-o',n+'.o']);objs.append(n+'.o')
# Only the normal ET_DYN link uses the Linux EABI target because Zig's
# freestanding target does not support a shared ELF. No libc or OS dependency.
cc(['-target','arm-linux-gnueabi','-mcpu=cortex_a9','-marm','-mfloat-abi=soft','-shared','-nostdlib',
    '-Wl,--gc-sections','-Wl,-Bsymbolic','-Wl,--no-undefined','-Wl,--version-script=exports.map',*objs,'-o','phase4_callable.so'])
# Separate, independently linked synthetic caller: only byte-runtime helpers linked.
cc(target+common+['-fno-pic','-fno-pie','-c','callable_caller.c','-o','callable_caller.o'])
cc(target+['-nostdlib','-Wl,--gc-sections','-Wl,-T,caller.ld','-Wl,-e,arm_callable_probe','callable_caller.o','freestanding_support.o','-o','callable_caller.elf'])
for mode,name in [('trace','shown.bin'),('hidden','hidden.bin'),('mixed','mixed.bin')]:
    with (out/name).open('wb') as f:subprocess.run(['node','producer_fixture.js','original_scan_adapter.js','--'+mode],cwd=out,stdout=f,check=True)
print('Built source-only synthetic callable ELF/caller in',out)
