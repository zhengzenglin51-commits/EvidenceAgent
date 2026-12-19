"""Extract only the docs_src snippets referenced by the Chinese tutorial + LICENSE from the FastAPI sdist."""
from __future__ import annotations

import re
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "fastapi-zh"
DST = ROOT / "data" / "raw" / "fastapi-docs-src"

def main(sdist: str) -> None:
    include_paths: set[str] = set()
    for p in sorted(RAW.glob('*.md')):
        include_paths.update(re.findall(r'\{\*\s+(\S+)[^\n]*?\*\}', p.read_text(encoding='utf-8')))
    suffix_to_out: dict[str, str] = {}
    for raw in sorted(include_paths):
        if 'docs_src/' in raw:
            suffix = raw.split('docs_src/', 1)[1]
        else:
            suffix = raw.lstrip('./')
        suffix_to_out[f'fastapi-0.168.3/docs_src/{suffix}'] = suffix
    DST.mkdir(parents=True, exist_ok=True)
    extracted = 0
    with tarfile.open(sdist, 'r:gz') as tf:
        names = set(tf.getnames())
        for member, suffix in suffix_to_out.items():
            if member not in names:
                print('MISSING in sdist:', member)
                continue
            f = tf.extractfile(member)
            if f is None:
                continue
            out = DST / suffix
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(f.read())
            extracted += 1
        lic = 'fastapi-0.168.3/LICENSE'
        if lic in names:
            b = tf.extractfile(lic)
            if b is not None:
                (ROOT / 'data' / 'raw' / 'fastapi-LICENSE.txt').write_bytes(b.read())
    print(f'includes found: {len(include_paths)}; extracted: {extracted}')

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else r'C:\Users\25383\AppData\Local\Temp\fastapi_sdist\fastapi-0.168.3.tar.gz')
