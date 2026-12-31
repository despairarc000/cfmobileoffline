"""Build only the original synthetic source fixture for ARM32, no game input."""
import argparse,hashlib,os,shutil,subprocess
from pathlib import Path
here=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('--zig',type=Path,required=True)
parser.add_argument('--adapter',type=Path,required=True,help='Exact authorized authored original_scan_adapter.js from 85aa953')
parser.add_argument('--out',type=Path,required=True,help='New output directory, must not exist')
parser.add_argument('--cache',type=Path,help='Optional existing isolated Zig compiler cache')
args=parser.parse_args()
zig=args.zig.resolve(); adapter=args.adapter.resolve(); out=args.out.resolve()
assert subprocess.check_output([str(zig),'version'],text=True).strip()=='0.14.1'
expected={
 'phase4_policy.c':'74bd014b08a659003fcaf614032d15e0968a613d558f4b60c8117da57a89dcb2',
 'phase4_policy.h':'fba36d40f2d62401292bd31be33bf5683fdea3a8c23f730126776f5792e375ae',
 'phase4_observation_bridge.c':'645907ae5e5a98bccbf884793b922db66ae63f1f3e4f27cad40cceca8b5130c9',
 'phase4_observation_bridge.h':'7367bd85309f56e9acb9e28159da5ef0092ddc73863f67c9227ed68f0a387560',
 'producer_fixture.js':'3005093f84010dbc9fa69d50899259395e4ff98078c6a4a23ab3fcd49ee06b7f',
 'python_reference_trace.json':'caf75d20cab8a5b53d54170444fa2c4054eed247348dc2e26850f7a874481e96',
 'original_scan_adapter.js':'2402e34f590813989d9241859d9b93fa5f274b1db558731ebac6c13fc551927c',
}
files={name:here.parent/name for name in expected if name!='original_scan_adapter.js'}
files['original_scan_adapter.js']=adapter
for name,path in files.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest()==expected[name],f'Unexpected source {name}'
out.mkdir(parents=True)
for name,path in files.items():shutil.copyfile(path,out/name)
for name in ('arm_probe.c','freestanding_support.c','fixture.ld','run_arm.py'):
    shutil.copyfile(here/name,out/name)
(out/'freestanding').mkdir()
shutil.copyfile(here/'freestanding'/'string.h',out/'freestanding'/'string.h')
env=os.environ.copy()
env['ZIG_GLOBAL_CACHE_DIR']=str(args.cache.resolve() if args.cache else out/'cache-global')
env['ZIG_LOCAL_CACHE_DIR']=str(out/'cache-local')
target=['-target','arm-freestanding-eabi','-mcpu=cortex_a9','-marm','-mfloat-abi=soft']
flags=target+['-mno-unaligned-access','-ffreestanding','-fno-builtin','-fno-stack-protector','-fno-pic','-fno-pie','-fno-unwind-tables','-fno-asynchronous-unwind-tables','-ffunction-sections','-fdata-sections','-fstack-usage','-Os','-std=c11','-Wall','-Wextra','-Wpedantic','-Werror','-I','freestanding']
for f in ['phase4_policy','phase4_observation_bridge','freestanding_support','arm_probe']:
    subprocess.run([str(zig),'cc',*flags,'-c',f+'.c','-o',f+'.o'],cwd=out,env=env,check=True)
for mode,name in [('trace','shown.bin'),('hidden','hidden.bin'),('mixed','mixed.bin')]:
    with (out/name).open('wb') as f:
        subprocess.run(['node','producer_fixture.js','original_scan_adapter.js','--'+mode],cwd=out,stdout=f,check=True)
subprocess.run([str(zig),'cc',*target,'-nostdlib','-Wl,--gc-sections','-Wl,-T,fixture.ld','-Wl,-e,arm_probe','phase4_policy.o','phase4_observation_bridge.o','freestanding_support.o','arm_probe.o','-o','arm_probe.elf'],cwd=out,env=env,check=True)
print('Built independent synthetic ARM32 objects and ELF in',out)
