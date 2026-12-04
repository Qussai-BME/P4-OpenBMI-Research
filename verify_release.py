#!/usr/bin/env python3
import csv, hashlib, pathlib, sys
root=pathlib.Path(__file__).resolve().parent
manifest=root/"SHA256SUMS.csv"
bad=[]; count=0
with manifest.open(encoding="utf-8",newline="") as f:
    for row in csv.DictReader(f):
        p=root/row["relative_path"]; count+=1
        if not p.is_file():
            bad.append((row["relative_path"],"MISSING")); continue
        if p.stat().st_size != int(row["size_bytes"]):
            bad.append((row["relative_path"],"SIZE")); continue
        h=hashlib.sha256()
        with p.open("rb") as stream:
            for chunk in iter(lambda:stream.read(1024*1024),b""): h.update(chunk)
        if h.hexdigest()!=row["sha256"]:
            bad.append((row["relative_path"],"SHA256"))
print(f"checked={count} mismatches={len(bad)}")
for item in bad: print(*item,sep="\t")
sys.exit(1 if bad else 0)
