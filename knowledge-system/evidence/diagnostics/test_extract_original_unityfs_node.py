import hashlib
from pathlib import Path
import struct
import tempfile
import unittest
import zipfile

from lz4 import block as lz4_block
from extract_original_unityfs_node import extract, BadSource

ENTRY = 'assets/bin/Data/data.unity3d'


def create_apk(apk, *, info_at_end=False, corrupted_unused=False, needs_padding=False,
               unflagged_aligned_info=False):
    target = (b'valid, real-looking unity serialized bytes\x00'*15)[:401]
    data = b'z'*251 + target + b'x'*1099
    blocks = [data[i:i+256] for i in range(0, len(data), 256)]
    compressed=[]
    for i,v in enumerate(blocks):
        b=lz4_block.compress(v, store_size=False)
        if corrupted_unused and i==len(blocks)-1:
            b=b'garbage'
        compressed.append(b)
    desc = b'\0'*16+struct.pack('>I',len(blocks))
    for raw,packed in zip(blocks,compressed):
        desc+=struct.pack('>IIH',len(raw),len(packed),3)
    desc+=struct.pack('>I',2)
    for off,length,name in [(0,251,'unused.bytes'),(251,len(target),'sharedassets3.assets')]:
        desc+=struct.pack('>QQI',off,length,4)+name.encode()+b'\0'
    binfo=lz4_block.compress(desc,store_size=False)
    flags=0x43 | (0x80 if info_at_end else 0) | (0x200 if needs_padding else 0)
    prefix=b'UnityFS\0'+struct.pack('>I',7)+b'2020.3.12f1\0'+b'test\0'
    n=len(prefix)+20
    pad=(-n)%16 if needs_padding else 0
    if info_at_end:
        size=n+pad+sum(len(x) for x in compressed)+len(binfo)
        header=prefix+struct.pack('>QIII',size,len(binfo),len(desc),flags)+b'\0'*pad
        content=header+b''.join(compressed)+binfo
    else:
        legacy_pad = ((-n) % 16) if unflagged_aligned_info and not needs_padding else 0
        n2=n+pad+legacy_pad+len(binfo)
        pad2=(-n2)%16 if needs_padding else 0
        size=n2+pad2+sum(len(x) for x in compressed)
        header=prefix+struct.pack('>QIII',size,len(binfo),len(desc),flags)+b'\0'*pad
        content=header+b'\0'*legacy_pad+binfo+b'\0'*pad2+b''.join(compressed)
    assert len(content)==size
    with zipfile.ZipFile(apk,'w') as z:
        z.writestr(ENTRY,content,compress_type=zipfile.ZIP_STORED)
    return target

class TargetedExtraction(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.apk=Path(self.tmp.name)/'original.apk'
        self.output=Path(self.tmp.name)/'node.assets'

    def call(self,**opts):
        sha=hashlib.sha256(self.apk.read_bytes()).hexdigest()
        return extract(self.apk,self.output,expected_sha=sha,**opts)

    def test_blocks_info_at_start_and_selective_contents(self):
        wanted=create_apk(self.apk,corrupted_unused=True)
        result=self.call()
        self.assertEqual(self.output.read_bytes(),wanted)
        self.assertTrue(result['original_apk_unchanged'])
        self.assertEqual(result['node_bytes'],len(wanted))

    def test_blocks_info_at_end(self):
        wanted=create_apk(self.apk,info_at_end=True)
        self.call()
        self.assertEqual(self.output.read_bytes(),wanted)

    def test_padded_header_at_end(self):
        wanted=create_apk(self.apk,info_at_end=True,needs_padding=True)
        self.call()
        self.assertEqual(self.output.read_bytes(),wanted)

    def test_padded_header_at_start(self):
        wanted=create_apk(self.apk,needs_padding=True)
        self.call()
        self.assertEqual(self.output.read_bytes(),wanted)

    def test_unflagged_aligned_blocks_info(self):
        wanted=create_apk(self.apk,unflagged_aligned_info=True)
        self.call()
        self.assertEqual(self.output.read_bytes(),wanted)

    def test_hash_mismatch_refuses_all_outputs(self):
        create_apk(self.apk)
        with self.assertRaisesRegex(BadSource,'unexpected APK SHA-256'):
            extract(self.apk,self.output,expected_sha='0'*64)
        self.assertFalse(self.output.exists())

    def test_existing_output_not_replaced(self):
        create_apk(self.apk)
        self.output.write_text('protected')
        with self.assertRaisesRegex(BadSource,'output must be new'):
            self.call()
        self.assertEqual(self.output.read_text(),'protected')

    def test_missing_node_no_output(self):
        create_apk(self.apk)
        with self.assertRaisesRegex(BadSource,'expected exactly one matching'):
            self.call(target='nothing.assets')
        self.assertFalse(self.output.exists())

    def test_size_cap_no_output(self):
        create_apk(self.apk)
        with self.assertRaisesRegex(BadSource,'target node is missing, oversized'):
            self.call(max_node=20)
        self.assertFalse(self.output.exists())

    def test_crc_mismatch_ignored_only_for_stored_entry(self):
        wanted=create_apk(self.apk)
        z=bytearray(self.apk.read_bytes())
        p=z.index(b'PK\x01\x02')
        z[p+16:p+20]=b'\x33\x22\x11\x00'
        self.apk.write_bytes(z)
        self.call()
        self.assertEqual(self.output.read_bytes(),wanted)

if __name__=='__main__':
    unittest.main()

