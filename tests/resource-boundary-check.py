#!/usr/bin/env python3
"""精确故障注入补充单测；真实子进程信号测试仍以 resource-check.py 为准。"""
import argparse, importlib.machinery, importlib.util, json, os, signal, sys
from pathlib import Path
from unittest.mock import patch
p=argparse.ArgumentParser();p.add_argument('--helper',type=Path,required=True);p.add_argument('--catalog',type=Path,required=True);p.add_argument('--sources',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
sys.dont_write_bytecode=True
loader=importlib.machinery.SourceFileLoader('resource_helper',str(a.helper));spec=importlib.util.spec_from_loader(loader.name,loader);m=importlib.util.module_from_spec(spec);loader.exec_module(m)
m.CATALOG=a.catalog.resolve();c,members,sha=m.load_catalog();item=members['msp/MSMS-Pos-MetaboBASE'];out=a.out.resolve();out.mkdir();rows=[]
signal.signal(signal.SIGINT,m.interrupted);signal.signal(signal.SIGTERM,m.interrupted)
def args(root):return argparse.Namespace(root=root,cache=None,source_dir=a.sources.resolve(),reserve_bytes=16*1024*1024)
for phase,sig in [('root-marker',signal.SIGINT),('mkdtemp-return',signal.SIGTERM)]:
    root=out/phase
    if phase=='root-marker':
        orig=m.put_json
        def injected(stream,obj):
            orig(stream,obj)
            if 'identity' in obj:os.kill(os.getpid(),sig)
        point=patch.object(m,'put_json',injected)
    else:
        orig=m.tempfile.mkdtemp
        def injected(*args,**kwargs):
            path=orig(*args,**kwargs);os.kill(os.getpid(),sig);return path
        point=patch.object(m.tempfile,'mkdtemp',injected)
    try:
        with point:m.install(args(root),c,item,sha)
    except SystemExit as e:assert e.code==128+sig
    else:raise AssertionError('injection did not interrupt')
    assert not list(root.glob('.root-*.json'))
    assert not list((root/'.staging').glob('member-*'))
    assert not (root/'members'/item['id']).exists()
    m.install(args(root),c,item,sha);m.install(args(root),c,item,sha)
    rows.append(dict(phase=phase,signal=int(sig),cleanup=True,recovery=True,idempotent=True))
root=out/'stage-parent-swap'
outside=out/'external';outside.mkdir();(outside/'sentinel').write_text('preserve')
orig=m.shutil.copyfileobj
def swap(source,dest):
    orig(source,dest)
    (root/'.staging').rename(root/'.staging-saved')
    (root/'.staging').symlink_to(outside, target_is_directory=True)
with patch.object(m.shutil,'copyfileobj',swap):
    try:m.install(args(root),c,item,sha)
    except ValueError as error:assert 'staging location changed' in str(error)
    else:raise AssertionError('replaced staging parent accepted')
assert list(outside.iterdir())==[outside/'sentinel'] and (outside/'sentinel').read_text()=='preserve'
assert not list((root/'.staging-saved').iterdir())
(root/'.staging').unlink();(root/'.staging-saved').rename(root/'.staging')
m.install(args(root),c,item,sha);m.install(args(root),c,item,sha)
rows.append(dict(phase='stage-parent-swap',external_untouched=True,recovery=True,idempotent=True))
(out/'receipt.json').write_text(json.dumps(rows,indent=2));print('PASS precise boundary faults',len(rows))
