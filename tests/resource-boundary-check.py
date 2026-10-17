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
        orig=m.write_json
        def injected(path,obj):
            orig(path,obj)
            if path.name.startswith('.root-'):os.kill(os.getpid(),sig)
        point=patch.object(m,'write_json',injected)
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
(out/'receipt.json').write_text(json.dumps(rows,indent=2));print('PASS precise boundary faults',len(rows))
