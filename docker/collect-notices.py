#!/usr/bin/python3
"""Preserve package identity and bundled notices; no runtime code transformation."""
import hashlib
import json
from pathlib import Path
import shutil
import sys

cache, assets, output = map(Path,sys.argv[1:])
data = json.loads(assets.read_text())
output.mkdir(parents=True)
shutil.copyfile(assets,output/'project.assets.json')
records = []
for item, info in sorted(data['libraries'].items()):
    if info['type'] != 'package':
        continue
    source = cache/info['path']
    dest = output/info['path']
    dest.mkdir(parents=True)
    files=[]
    for path in sorted(source.rglob('*')):
        if not path.is_file():
            continue
        name=path.name.lower()
        if path.suffix == '.nuspec' or any(token in name for token in ('license','notice','copying','copyright','readme')):
            relative=path.relative_to(source)
            (dest/relative).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(path,dest/relative)
            files.append(dict(path=str(relative),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    records.append(dict(package=item,nuget_sha512=info['sha512'],files=files))
# Self-contained CoreCLR runtime carries its own license and third-party notices.
for source in sorted(cache.glob('microsoft.netcore.app.runtime.linux-x64/*')):
    dest=output/'dotnet-runtime'/source.name
    dest.mkdir(parents=True)
    for path in source.iterdir():
        if path.is_file() and any(t in path.name.lower() for t in ('license','notice')):
            shutil.copyfile(path,dest/path.name)
(output/'inventory.json').write_text(json.dumps(records,indent=2)+'\n')
print('preserved package metadata/notices:',len(records))
