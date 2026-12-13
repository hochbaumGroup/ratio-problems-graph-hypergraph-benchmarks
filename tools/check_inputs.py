#!/usr/bin/env python3
"""Verify archive inputs against recorded SHA-256 values, without running solvers."""
import csv, hashlib, pathlib, sys
root=pathlib.Path(__file__).resolve().parent.parent
rows=list(csv.DictReader((root/'manifests/input_sha256.csv').open()))
fail=[]
for r in rows:
 p=root/r['relative_path']
 got=hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else '<MISSING>'
 if got!=r['sha256']:fail.append((r['relative_path'],got,r['sha256']))
print(f'Validated {len(rows)-len(fail)}/{len(rows)} original input file hashes.')
if fail:
 for rec in fail[:15]:print('ERROR:',*rec)
 sys.exit(1)
