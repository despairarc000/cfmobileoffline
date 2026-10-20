#!/usr/bin/env python3
"""Build the complete E3 GR-team knife/chase/hop diagnostic from the local original.
Reuses the established exact-APK rebuild/signature/integrity workflow.
Never downloads a game, installs, uninstalls or overwrites the original.
"""
import argparse,json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'native'))
import build_grai_recovery as builder
import patch_team_melee_e3 as e3

def build(original,output,keystore=None,alias='cfmobileoffline'):
    previous_spec,previous_transform=builder.SPEC,builder.transform
    try:
        builder.SPEC=e3.SPEC;builder.transform=e3.transform
        return builder.build(original,output,keystore,alias)
    finally:
        builder.SPEC=previous_spec;builder.transform=previous_transform

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('original',type=Path);p.add_argument('output',type=Path);p.add_argument('--keystore',type=Path);p.add_argument('--alias',default='cfmobileoffline');a=p.parse_args()
    try:print(json.dumps(build(a.original,a.output,a.keystore,a.alias),indent=2))
    except (ValueError,OSError,subprocess.CalledProcessError) as ex:raise SystemExit(str(ex))
