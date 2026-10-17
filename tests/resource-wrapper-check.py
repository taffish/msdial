#!/usr/bin/env python3
"""真实 wrapper 的完整资源发现负向门；不改生产系统前缀，不依赖宿主机容器路径。"""
import argparse, hashlib, json, os, shutil, subprocess, tempfile
from pathlib import Path
p=argparse.ArgumentParser()
for name in ('app','out','sources','core','backend'):p.add_argument('--'+name,required=True)
p.add_argument('--sif');a=p.parse_args()
app=Path(a.app).resolve();out=Path(a.out).resolve();out.mkdir(mode=0o700)
wrapper=app/'target/taf-msdial-v5.5.260817-r1';rows=[]
env=dict(os.environ,TAFFISH=a.core,TAF_HISTORY_MODE='off',TAFFISH_USER_HOME=str(out/'user'),TAFFISH_SYSTEM_HOME=str(out/'system'),XDG_DATA_HOME=str(out/'xdg'),TAFFISH_CONTAINER_BACKEND=a.backend,TAFFISH_DOCKER_RUN_ARGS='--network none',TAFFISH_PODMAN_RUN_ARGS='--network none',TAFFISH_APPTAINER_RUN_ARGS='--net --network none --no-mount bind-paths')
if a.sif:
    cache=out/'user/images/sif';cache.mkdir(parents=True)
    (cache/'ghcr.io_taffish_msdial_5.5.260817-r1.sif').symlink_to(Path(a.sif).resolve())
for name in ('resource-contract-check.py','resource-boundary-check.py'):shutil.copy2(app/'tests'/name,out/name)
shutil.copytree(a.sources,out/'sources')
(out/'environment.py').write_text('import os\nassert os.environ["TAFFISH_ENV"]=="TAFFISH"\nassert os.environ["TAFFISH_NAME"]=="msdial"\nprint("environment-PASS")\n')
def run(label,args,extra=None,rc=0,contains=None):
    en=dict(env);en.update(extra or {})
    with tempfile.TemporaryDirectory(dir=out,prefix='scratch-') as scratch:
        if a.backend=='apptainer':en['TAFFISH_APPTAINER_RUN_ARGS']+=' --workdir '+scratch
        r=subprocess.run([str(wrapper),*args],cwd=out,env=en,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=300)
    (out/(label+'.log')).write_text(r.stdout)
    ok=r.returncode==rc and (contains is None or contains in r.stdout)
    rows.append(dict(label=label,exit=r.returncode,expected=rc,passed=ok));(out/'receipt.json').write_text(json.dumps(rows,indent=2))
    assert ok,(label,r.stdout);print(label,'PASS',flush=True)
    return r.stdout
run('environment',['python3','environment.py'],contains='environment-PASS')
run('permission-space-contracts',['python3','resource-contract-check.py','contracts','sources'],contains='PASS resource contracts')
run('early-interrupt-boundaries',['python3','resource-boundary-check.py','--helper','/usr/local/bin/msdial-resources','--catalog','/opt/msdial/share/resources.json','--sources','sources','--out','boundaries'],contains='PASS precise boundary faults')
root=out/'library';root.mkdir();member='msp/MSMS-Pos-MetaboBASE'
run('prepare',['msdial-resources','install','--member',member,'--root','/library-install','--source-dir','sources'],{'TAFFISH_MSDIAL_LIBRARY_INSTALL_ROOT':str(root)})
env['TAFFISH_MSDIAL_LIBRARY_PATH']=str(root)
payload=root/'members'/member/'MSMS-Pos-MetaboBASE.msp';manifest=payload.parent/'MANIFEST.json';marker=root/'ROOT.json';ready=payload.parent/'READY'
def invalid(label,path,data):
    saved=path.read_bytes();path.write_bytes(data)
    try:run(label,['--','--version'],rc=64,contains='failed full integrity')
    finally:path.write_bytes(saved)
run('valid-root',['--','--version'],contains='5.5.260817')
alias=out/'alias';alias.symlink_to(root,target_is_directory=True)
run('valid-root-alias',['msdial-resources','verify-root'],{'TAFFISH_MSDIAL_LIBRARY_PATH':str(alias)},contains='verified root: 1 members')
invalid('truncated-payload',payload,b'x')
data=payload.read_bytes();invalid('same-size-corruption',payload,bytes([data[0]^1])+data[1:])
invalid('bad-root-json',marker,marker.read_bytes()+b'INVALID')
invalid('bad-manifest-json',manifest,manifest.read_bytes()+b'INVALID')
data=marker.read_text();invalid('duplicate-json-key',marker,data.replace('{','{"identity":"untrusted",',1).encode())
invalid('wrong-ready',ready,b'0'*64+b'\n')
data=json.loads(manifest.read_text());data['member']['id']='msp/unknown';invalid('wrong-member',manifest,json.dumps(data).encode())
for label,path in [('linked-payload',payload),('linked-manifest',manifest),('linked-family',root/'members/msp'),('linked-members',root/'members')]:
    saved=out/('saved-'+label);path.rename(saved);path.symlink_to(saved,target_is_directory=saved.is_dir())
    try:run(label,['--','--version'],rc=64)
    finally:path.unlink();saved.rename(path)
for label,path in [('extra-payload',payload.parent/'unexpected.msp'),('unknown-member',root/'members/msp/unknown'),('unknown-family',root/'members/unknown')]:
    if label=='extra-payload':path.write_text('unexpected')
    else:path.mkdir()
    try:run(label,['--','--version'],rc=64)
    finally:
        if path.is_dir():path.rmdir()
        else:path.unlink()
run('recovered-root',['msdial-resources','verify-root'],contains='verified root: 1 members')
run('verify-not-argv-replaced',['python3','environment.py'],contains='environment-PASS')
print('PASS repaired wrapper',a.backend,len(rows))
