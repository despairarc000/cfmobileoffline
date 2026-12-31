"""Small synthetic package fixtures; no game data, signing command or filesystem output."""
import io,struct,zipfile,zlib,json
import build_isolated_respawn_package as a
import build_packaging_control as c
import build_phase2_package as p
def fixture(payload=b"opaque source fixture",other=b"fixture behavior",bad_crc=False,sig=False):
    f=io.BytesIO()
    with zipfile.ZipFile(f,"w") as z:
        z.writestr(a.NATIVE,payload,compress_type=zipfile.ZIP_STORED)
        z.writestr("AndroidManifest.xml",b"fictional manifest fixture")
        z.writestr("assets/bundle",other,compress_type=zipfile.ZIP_STORED)
        z.writestr("assets/data",b"unchanged",compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("META-INF/non-signature",b"must remain")
        z.writestr("assets/empty-directory/",b"")
        if sig:
            z.writestr("META-INF/MANIFEST.MF",b"synthetic signature-record only")
            z.writestr("META-INF/SIGNER.SF",b"not a cryptographic signature")
            z.writestr("META-INF/SIGNER.RSA",b"not a certificate")
    raw=f.getvalue()
    crc=zlib.crc32(other)&0xffffffff
    stale=crc^123
    recover=("assets/bundle",stale,crc,a.sha(other))
    if bad_crc:
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            info=z.getinfo("assets/bundle")
            # Fixture is ZIP32, local/central CRC only; data remains unchanged.
            b=bytearray(raw);struct.pack_into("<I",b,info.header_offset+14,stale)
            pos=z.start_dir
            while b[pos:pos+4]==b"PK\x01\x02":
                nl,el,cl=struct.unpack_from("<HHH",b,pos+28)
                if b[pos+46:pos+46+nl]==b"assets/bundle":
                    struct.pack_into("<I",b,pos+16,stale);break
                pos+=46+nl+el+cl
            raw=bytes(b)
    return io.BytesIO(raw),recover if bad_crc else None
def run():
    original,recover=fixture(bad_crc=True,sig=True)
    old,met=a.original_snapshot(original,c,recover,6)
    rollback,_=fixture(sig=True)
    assert a.rollback_payloads(rollback,c,old,met)
    candidate=b"opaque changed fixture bytes"
    out=io.BytesIO();expected=a.rebuild_zip(original,out,c,recover,old,met,candidate)
    assert a.verify_zip(out,c,p,old,expected,met,candidate,1)["all_stored_aligned"]
    assert old["META-INF/non-signature"]==expected["META-INF/non-signature"]
    assert old["assets/empty-directory/"]==expected["assets/empty-directory/"]
    assert old["assets/bundle"]==expected["assets/bundle"] and old[a.NATIVE]!=expected[a.NATIVE]
    with zipfile.ZipFile(out,"r") as z:
        assert z.getinfo("assets/bundle").CRC==recover[2] and not any(c.signature(x.filename) for x in z.infolist())
    key="a"*64
    assert a.signer_match(key,key,key)
    assert p.parse_apksigner_report("Verifies\nVerified using v1 scheme (JAR signing): true\nNumber of signers: 1\nSigner #1 certificate SHA-256 digest: "+key,"")==key
    failures=[]
    def refused(name,fn):
        try:fn()
        except (ValueError,zipfile.BadZipFile) as e:failures.append({"test":name,"reason":str(e)})
        else:raise AssertionError("accepted malformed: "+name)
    assert a.admission()["blocked"]
    refused("unknown evidence before path I/O",lambda:a.run(None,None,None,None,None,None))
    refused("rollback changed game native",lambda:a.rollback_payloads(fixture(payload=b"other native")[0],c,old,met))
    refused("rollback changed unrelated data",lambda:a.rollback_payloads(fixture(other=b"changed data")[0],c,old,met))
    refused("wrong rollback/key cert",lambda:a.signer_match(key,"b"*64))
    refused("wrong output cert",lambda:a.signer_match(key,key,"c"*64))
    refused("no rollback certificate",lambda:a.signer_match(key,None))
    refused("unsigned/negative SDK report",lambda:p.parse_apksigner_report("DOES NOT VERIFY",""))
    refused("two signer report",lambda:p.parse_apksigner_report("Verifies\nVerified using v1 scheme (JAR signing): true\nNumber of signers: 2",""))
    refused("mixed v1 and v2 report",lambda:p.parse_apksigner_report("Verifies\nVerified using v1 scheme (JAR signing): true\nVerified using v2 scheme: true\nNumber of signers: 1",""))
    refused("no positive verified JAR scheme",lambda:p.parse_apksigner_report("Verifies\nNumber of signers: 1",""))
    refused("wrong stale payload fingerprint",lambda:a.original_snapshot(original,c,recover[:3]+("0"*64,),6))
    refused("wrong entry count",lambda:a.original_snapshot(original,c,recover,7))
    refused("unchanged native target",lambda:a.rebuild_zip(original,io.BytesIO(),c,recover,old,met,b"opaque source fixture"))
    refused("changed original source",lambda:a.rebuild_zip(fixture(other=b"modified")[0],io.BytesIO(),c,None,old,met,candidate))
    refused("candidate archive tampered",lambda:a.verify_zip(fixture(payload=candidate,other=b"modified")[0],c,p,old,expected,met,candidate,1))
    refused("candidate archive merely unaligned",lambda:a.verify_zip(fixture(payload=candidate)[0],c,p,old,expected,met,candidate,1))
    wrong=dict(expected);wrong["assets/data"]={"bytes":1,"sha256":"1"*64}
    refused("wrong declared change set",lambda:a.verify_zip(out,c,p,old,wrong,met,candidate,1))
    return {"synthetic_archive_payload_verification":True,"synthetic_crc_normalization":True,
            "synthetic_stored_alignment_verified":True,"signer_report_fixture_only":True,"new_cryptographic_signing_test":False,
            "negative_controls":len(failures),"negatives":failures,"admission":a.admission(),"actual_vendor_apk_built":False}
if __name__=="__main__":print(json.dumps(run(),indent=2,sort_keys=True))
