"""Build only the CLI dispatcher against the pinned release; never rebuild analysis libraries."""
import hashlib
import json
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

def digest(file):
    with file.open('rb') as stream:
        return hashlib.sha256(stream.read()).hexdigest()

mode, original, output, *args = sys.argv[1:]
original = Path(original)
output = Path(output)
deps_name = 'MSDIALCUI.deps.json'
config_name = 'MSDIALCUI.runtimeconfig.json'
deps = json.loads((original/deps_name).read_text())
target = deps['targets'][deps['runtimeTarget']['name']]
assert deps['runtimeTarget']['name'].endswith('/linux-x64')
cli = 'MSDIALCUI/1.0.0'
reader = 'RawDataHandler-Vendor-UnSupported/1.3.9725.142'
assert cli in target and reader in target and 'System.Data.SQLite.Core/1.0.112.2' in target
[pack] = [key for key in target if deps['libraries'][key]['type'] == 'runtimepack']
assert pack == 'runtimepack.Microsoft.NETCore.App.Runtime.linux-x64/8.0.31'
refs = sorted({Path(p).name for k,v in target.items() if k not in (cli,pack) for p in v.get('runtime',{})})
if mode == 'references':
    project = ET.Element('Project')
    group = ET.SubElement(project,'ItemGroup')
    for item in ('ProjectReference','PackageReference'):
        ET.SubElement(group,item,Remove=f'@({item})')
    for name in refs:
        assert (original/name).is_file(),name
        ref = ET.SubElement(group,'Reference',Include=Path(name).stem)
        ET.SubElement(ref,'HintPath').text = str(original/name)
        ET.SubElement(ref,'Private').text = 'false'
    ET.ElementTree(project).write(output)
elif mode == 'assemble':
    cli_dir, assets_path = map(Path,args)
    assets = json.loads(assets_path.read_text())
    assert not assets['libraries'] and not any(assets['targets'].values()), 'unexpected compiler dependency'
    output.mkdir()
    provenance = output/'share/provenance'
    provenance.mkdir(parents=True)
    old_runtime = {Path(p).name for kind in ('runtime','native') for p in target[pack].get(kind,{})}
    assert {'libcoreclr.so','libhostfxr.so','libhostpolicy.so','System.Private.CoreLib.dll'} <= old_runtime
    assert not old_runtime.intersection(refs+['MSDIALCUI','MSDIALCUI.dll','SQLite.Interop.dll'])
    originals = {}
    for file in sorted(original.rglob('*')):
        if not file.is_file():continue
        rel = file.relative_to(original)
        if str(rel) in old_runtime or str(rel) in (deps_name,config_name,'MSDIALCUI.dll'):continue
        dest = output/rel
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(file,dest)
        originals[str(rel)] = digest(file)
        assert digest(dest)==originals[str(rel)],rel
    assert {'MSDIALCUI','SQLite.Interop.dll',*refs} <= set(originals)
    (output/'MSDIALCUI').chmod(0o755)
    for name in (deps_name,config_name):
        shutil.copyfile(original/name,provenance/('original-'+name))
    del target[pack],deps['libraries'][pack]
    assert target[cli]['dependencies'].pop(pack.split('/')[0])=='8.0.31'
    (output/deps_name).write_text(json.dumps(deps,indent=2)+'\n')
    config = json.loads((original/config_name).read_text())
    [framework] = config['runtimeOptions'].pop('includedFrameworks')
    assert framework=={'name':'Microsoft.NETCore.App','version':'8.0.31'}
    config['runtimeOptions']['framework'] = framework
    (output/config_name).write_text(json.dumps(config,indent=2)+'\n')
    shutil.copyfile(cli_dir/'MSDIALCUI.dll',output/'MSDIALCUI.dll')
    shutil.copyfile(assets_path,provenance/'cli-project.assets.json')
    receipt = dict(original_files=originals,reader=reader,
                   original_cli_sha256=digest(original/'MSDIALCUI.dll'),
                   patched_cli_sha256=digest(output/'MSDIALCUI.dll'))
    (provenance/'release-files.json').write_text(json.dumps(receipt,indent=2)+'\n')
else:
    raise ValueError('expected references or assemble')
