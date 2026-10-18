#!/usr/bin/env python3
"""Exact-build E1 native patch. Standard library only; never changes its input."""
import argparse
import hashlib
import json
import os
from pathlib import Path

SPEC = Path(__file__).with_name('grai_recovery_e1.json')

def digest(data):
    return hashlib.sha256(data).hexdigest()

def transform(data, spec, rollback=False):
    expected_hash = spec['patched_native_sha256'] if rollback else spec['original_native_sha256']
    if digest(data) != expected_hash:
        raise ValueError('Unsupported native SHA-256; refusing to modify bytes')
    result = bytearray(data)
    spans = []
    for patch in [spec[key] for key in ('hook', 'payload', 'rx_sizes')] + spec.get('extra_patches', []):
        before = bytes.fromhex(patch['replacement' if rollback else 'expected'])
        after = bytes.fromhex(patch['expected' if rollback else 'replacement'])
        start = patch['offset']
        end = start + len(before)
        if len(before) != len(after) or start < 0 or end > len(data):
            raise ValueError('Invalid patch bounds')
        if any(start < hi and lo < end for lo, hi in spans):
            raise ValueError('Overlapping patch ranges')
        spans.append((start, end))
        if data[start:end] != before:
            raise ValueError('Unexpected original bytes at ' + hex(start))
        result[start:end] = after
    expected_output = spec['original_native_sha256'] if rollback else spec['patched_native_sha256']
    if digest(result) != expected_output:
        raise ValueError('Unexpected output hash')
    return bytes(result)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('inspect', 'apply', 'rollback'))
    parser.add_argument('input', type=Path)
    parser.add_argument('output', nargs='?', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--diagnostic', action='store_true', help='Use the separate E1D diagnostic build specification')
    mode.add_argument('--shoot-reposition', action='store_true', help='Use the separate E2 shoot/reposition specification')
    args = parser.parse_args()
    spec_path = SPEC.with_name('grai_shoot_reposition_e2.json') if args.shoot_reposition else (SPEC.with_name('grai_recovery_e1d.json') if args.diagnostic else SPEC)
    spec = json.loads(spec_path.read_text())
    data = args.input.read_bytes()
    if args.action == 'inspect':
        h = digest(data)
        print(json.dumps({'sha256': h, 'original': h == spec['original_native_sha256'], 'e1_candidate': h == spec['patched_native_sha256']}, indent=2))
        return
    if args.output is None:
        parser.error('output path is required')
    if args.output.resolve() == args.input.resolve():
        raise SystemExit('Refusing to overwrite input')
    output = transform(data, spec, args.action == 'rollback')
    with args.output.open('xb') as f:
        f.write(output)
        f.flush()
        os.fsync(f.fileno())
    print(json.dumps({'action': args.action, 'input_sha256': digest(data), 'output_sha256': digest(output), 'bytes': len(output), 'phone_tested': False}, indent=2))

if __name__ == '__main__':
    try:
        main()
    except (ValueError, FileExistsError) as exc:
        raise SystemExit(str(exc))
