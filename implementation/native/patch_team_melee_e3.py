#!/usr/bin/env python3
"""Exact-build E3 apply/rollback; stdlib only, never changes its input file."""
import argparse,hashlib,json,os,struct
from pathlib import Path
SPEC=Path(__file__).with_name('team_melee_chase_e3.json')
def sha(b):return hashlib.sha256(b).hexdigest()

def transform(data,spec,rollback=False):
    if spec.get('format')!='cf-team-e3-append-v1':raise ValueError('Unknown E3 specification')
    key='patched_native_sha256' if rollback else 'original_native_sha256'
    if sha(data)!=spec[key]:raise ValueError('Unsupported native SHA-256')
    size=spec['original_size'];app=bytes.fromhex(spec['append']['hex'])
    if spec['append']['offset']!=size or sha(app)!=spec['append']['sha256']:raise ValueError('Invalid append specification')
    if spec['patched_size']!=size+len(app):raise ValueError('Invalid native sizes')
    if rollback:
        if len(data)!=size+len(app) or data[size:]!=app:raise ValueError('Unexpected appended bytes')
        result=bytearray(data[:size])
    else:
        if len(data)!=size:raise ValueError('Unexpected original size')
        result=bytearray(data)
    spans=[]
    for p in spec['patches']:
        before=bytes.fromhex(p['replacement' if rollback else 'expected']);after=bytes.fromhex(p['expected' if rollback else 'replacement']);at=p['offset'];end=at+len(before)
        if not before or len(before)!=len(after) or at<0 or end>size:raise ValueError('Invalid patch bounds')
        if any(at<hi and lo<end for lo,hi in spans):raise ValueError('Overlapping patch ranges')
        spans.append((at,end))
        if result[at:end]!=before:raise ValueError('Unexpected bytes at '+hex(at))
        result[at:end]=after
    if not rollback:result.extend(app)
    expected=spec['original_native_sha256' if rollback else 'patched_native_sha256']
    if sha(result)!=expected:raise ValueError('Unexpected result hash')
    return bytes(result)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['inspect','apply','rollback']);p.add_argument('input',type=Path);p.add_argument('output',nargs='?',type=Path);a=p.parse_args();s=json.loads(SPEC.read_text());b=a.input.read_bytes()
    if a.action=='inspect':print(json.dumps({'sha256':sha(b),'original':sha(b)==s['original_native_sha256'],'e3_candidate':sha(b)==s['patched_native_sha256']},indent=2));return
    if not a.output or a.output.resolve()==a.input.resolve():p.error('new separate output is required')
    out=transform(b,s,a.action=='rollback')
    with a.output.open('xb') as f:f.write(out);f.flush();os.fsync(f.fileno())
    print(json.dumps({'native_sha256':sha(out),'bytes':len(out),'phone_tested':False},indent=2))
if __name__=='__main__':
    try:main()
    except (ValueError,OSError) as ex:raise SystemExit(str(ex))
