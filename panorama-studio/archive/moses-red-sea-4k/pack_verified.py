#!/usr/bin/env python3
"""Recover the exact nine delivered PNG byte streams from the GitHub archive."""
from pathlib import Path
import argparse, hashlib, io, json, zipfile
from PIL import Image

ROOT=Path(__file__).resolve().parent
HASH=lambda b:hashlib.sha256(b).hexdigest()
def filehash(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify_archive():
    manifest=json.loads((ROOT/'manifest.json').read_text())
    for a in manifest['committed_assets']:
        p=ROOT/a['path']
        if not p.is_file() or p.stat().st_size!=a['bytes'] or filehash(p)!=a['sha256']:
            raise ValueError(f'Archived asset mismatch: {a["path"]}')
    originals=[]
    for f in manifest['original_exports']['images']:
        name=f['archive_name']
        if name=='08.png':
            original=b''.join((ROOT/x).read_bytes() for x in manifest['storage_exception_08']['ordered_original_parts'])
            with Image.open(io.BytesIO(original)) as a, Image.open(ROOT/'images/08.png') as b:
                if a.size!=b.size or a.mode!=b.mode or a.tobytes()!=b.tobytes():
                    raise ValueError('Lossless 08 direct image differs from original pixels')
        else:original=(ROOT/'images'/name).read_bytes()
        if len(original)!=f['bytes'] or HASH(original)!=f['sha256']:raise ValueError(f'Original bytes mismatch: {name}')
        with Image.open(io.BytesIO(original)) as im:im.verify()
        with Image.open(io.BytesIO(original)) as im:
            if im.format!='PNG' or im.mode!='RGB' or im.size!=(2160,3840):raise ValueError(f'Invalid PNG {name}')
        originals.append((name,original))
    if len(originals)!=9 or originals[0][1]!=originals[-1][1] or len({HASH(x[1]) for x in originals[:-1]})!=8:
        raise ValueError('Uniqueness or exact closure failure')
    return manifest,originals
def main():
    p=argparse.ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group()
    g.add_argument('--verify-only',action='store_true');g.add_argument('--zip',type=Path)
    p.add_argument('--restore-dir',type=Path,help='Optional directory for exact original numbered PNGs')
    a=p.parse_args();m,items=verify_archive()
    if a.restore_dir:
        a.restore_dir.mkdir(parents=True,exist_ok=True)
        for n,b in items:
            f=a.restore_dir/n
            if f.exists():raise FileExistsError(f'Refusing to overwrite {f}')
        for n,b in items:(a.restore_dir/n).write_bytes(b)
    if a.zip:
        a.zip.parent.mkdir(parents=True,exist_ok=True)
        if a.zip.exists():raise FileExistsError(f'Refusing to overwrite {a.zip}')
        with zipfile.ZipFile(a.zip,'w',zipfile.ZIP_STORED) as z:
            for n,b in items:z.writestr(n,b)
        with zipfile.ZipFile(a.zip) as z:
            if z.testzip() is not None or z.namelist()!=[n for n,b in items]:raise ValueError('ZIP integrity/order failure')
            for n,b in items:
                if z.read(n)!=b:raise ValueError(f'ZIP member differs {n}')
        print(f'Created {a.zip}; all nine original member hashes verified. Container metadata/hash may differ from the delivered ZIP.')
    print('Verified all committed binary assets, exact nine original PNGs, 2160x3840 RGB, 8 unique + exact closing copy, and lossless image 08 recovery.')
if __name__=='__main__':main()
