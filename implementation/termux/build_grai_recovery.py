#!/usr/bin/env python3
"""Build a separate complete E1 APK; optionally sign with an existing local key.
Never installs, uninstalls, overwrites the input, or downloads another APK.
"""
import argparse, copy, hashlib, json, os, shutil, struct, subprocess, sys, tempfile, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'native'))
from patch_grai_recovery import transform, SPEC
APK_SHA='96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209'
NATIVE='lib/armeabi-v7a/libil2cpp.so'
BUNDLE='assets/bin/Data/data.unity3d'
OLD_SIGNATURES={'META-INF/MANIFEST.MF','META-INF/CERT.SF','META-INF/CERT.RSA'}
BUNDLE_OLD_CRC=0xbdcc3e03
BUNDLE_ACTUAL_CRC=0x57863c9a

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(8*1024*1024), b''):h.update(chunk)
    return h.hexdigest()

def build(src, dst, keystore=None, alias='cfmobileoffline', diagnostic=False, shoot_reposition=False):
    src=src.resolve();dst=dst.resolve()
    if diagnostic and shoot_reposition:raise ValueError('Choose either E1D diagnostic or the separate E2 shoot/reposition test')
    if src==dst or dst.exists():raise ValueError('Output must be a new file distinct from the original APK')
    receipt_path=dst.with_suffix(dst.suffix+'.json')
    if receipt_path.exists():raise ValueError('Output receipt already exists')
    if not src.is_file():raise ValueError('Original APK not found: '+str(src))
    if sha(src)!=APK_SHA:raise ValueError('Unsupported original APK SHA-256')
    if keystore and not shutil.which('jarsigner'):raise ValueError('jarsigner is unavailable; install OpenJDK before signing')
    if keystore and not keystore.is_file():raise ValueError('Existing local keystore not found')
    with zipfile.ZipFile(src) as z:
        names=z.namelist()
        if len(names)!=len(set(names)):raise ValueError('Original APK has duplicate ZIP names')
        info=z.getinfo(NATIVE);bundle=z.getinfo(BUNDLE)
        if info.compress_type!=zipfile.ZIP_STORED or bundle.CRC!=BUNDLE_OLD_CRC:raise ValueError('Unexpected original ZIP metadata')
        spec_path=SPEC.with_name('grai_shoot_reposition_e2.json') if shoot_reposition else (SPEC.with_name('grai_recovery_e1d.json') if diagnostic else SPEC)
        patch_spec=json.loads(spec_path.read_text())
        patched=transform(z.read(NATIVE),patch_spec)
        original_native_offset=info.header_offset
        original_entries={i.filename:copy.copy(i) for i in z.infolist()}
    dst.parent.mkdir(parents=True,exist_ok=True)
    temp=dst.with_name(dst.name+'.building')
    if temp.exists():raise ValueError('Temporary build file already exists')
    try:
        with src.open('rb') as f,temp.open('xb') as out:shutil.copyfileobj(f,out,8*1024*1024)
        # The exact original APK has stale CRC metadata for a ZIP_STORED bundle.
        # Repair only that known metadata; do not rewrite/decode its payload.
        with temp.open('r+b') as f:
            f.seek(bundle.header_offset);header=f.read(30)
            if header[:4]!=b'PK\x03\x04' or struct.unpack_from('<I',header,14)[0]!=BUNDLE_OLD_CRC:raise ValueError('Unexpected bundle local header')
            f.seek(bundle.header_offset+14);f.write(struct.pack('<I',BUNDLE_ACTUAL_CRC))
        with zipfile.ZipFile(temp,'a',allowZip64=True) as z:
            retained=[i for i in z.filelist if i.filename!=NATIVE and i.filename not in OLD_SIGNATURES]
            for i in retained:
                if i.filename==BUNDLE:i.CRC=BUNDLE_ACTUAL_CRC
            z.filelist=retained
            z.NameToInfo={i.filename:i for i in retained}
            # Old native/signature local records become unreferenced bytes; the new
            # central directory contains exactly one native entry and no old signer.
            newinfo=copy.copy(info);newinfo.extra=b''
            # Keep uncompressed native payload aligned to four bytes.
            base=z.start_dir+30+len(NATIVE.encode('utf-8'))
            pad=(-base-4)%4
            newinfo.extra=struct.pack('<HH',0xd935,pad)+b'\0'*pad
            z.writestr(newinfo,patched)
        with zipfile.ZipFile(temp) as z:
            if len(z.namelist())!=len(set(z.namelist())):raise ValueError('Output ZIP has duplicate names')
            if z.read(NATIVE)!=patched:raise ValueError('Native readback mismatch')
            for name,old in original_entries.items():
                if name==NATIVE or name in OLD_SIGNATURES:continue
                cur=z.getinfo(name)
                if (cur.header_offset,cur.file_size,cur.compress_size,cur.compress_type)!=(old.header_offset,old.file_size,old.compress_size,old.compress_type):raise ValueError('Unrelated ZIP entry moved or changed: '+name)
            bad=z.testzip()
            if bad:raise ValueError('Output ZIP integrity failure: '+bad)
            n=z.getinfo(NATIVE)
            with temp.open('rb') as f:
                f.seek(n.header_offset+26);nl,el=struct.unpack('<HH',f.read(4))
            if (n.header_offset+30+nl+el)%4:raise ValueError('Native payload is not four-byte aligned')
        signed=False
        if keystore:
            # Password is entered through jarsigner's terminal prompt, never in Git,
            # command arguments, environment dumps, or this receipt.
            subprocess.run(['jarsigner','-sigalg','SHA256withRSA','-digestalg','SHA-256','-keystore',str(keystore),str(temp),alias],check=True)
            verification=subprocess.run(['jarsigner','-J-Duser.language=en','-J-Duser.country=US','-verify',str(temp)],check=True,capture_output=True,text=True)
            if 'jar verified.' not in verification.stdout.lower():
                raise ValueError('jarsigner did not confirm a verified signature')
            signed=True
        # Exclusive publication refuses an output created while the build ran.
        with dst.open('xb') as out, temp.open('rb') as inp:
            shutil.copyfileobj(inp,out,8*1024*1024)
            out.flush()
            os.fsync(out.fileno())
        temp.unlink()
        receipt={'experiment':patch_spec['name'],'original_apk_sha256':APK_SHA,'output_apk_sha256':sha(dst),'patched_native_sha256':hashlib.sha256(patched).hexdigest(),'bytes':dst.stat().st_size,'signed_with_jarsigner':signed,'phone_tested':False,'bundle_crc_metadata_repaired':True,'bundle_payload_changed':False,'old_native_local_record_unreferenced':original_native_offset,'install_action':'none'}
        with receipt_path.open('x') as f:json.dump(receipt,f,indent=2);f.write('\n')
        return receipt
    finally:
        if temp.exists():temp.unlink()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('original',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--keystore',type=Path);p.add_argument('--alias',default='cfmobileoffline')
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--diagnostic',action='store_true',help='E1D: green activation/retry counter')
    mode.add_argument('--shoot-reposition',action='store_true',help='E2: separate two-shot/cover-seeking reposition test; no melee switching')
    a=p.parse_args();print(json.dumps(build(a.original,a.output,a.keystore,a.alias,a.diagnostic,a.shoot_reposition),indent=2))
if __name__=='__main__':
    try:main()
    except (ValueError,FileExistsError,subprocess.CalledProcessError) as e:raise SystemExit(str(e))
