#!/usr/bin/env python3
"""在真实 wrapper 内运行：严格 umask、空间不足、幂等与不改已有权限；空间算式另作精确单测。"""
import argparse, hashlib, importlib.machinery, importlib.util, json, os, shutil, subprocess, sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('sources',type=Path);a=p.parse_args()
out=a.out.resolve();out.mkdir(mode=0o700);sources=a.sources.resolve();rows=[]
loader=importlib.machinery.SourceFileLoader('resources','/usr/local/bin/msdial-resources')
spec=importlib.util.spec_from_loader(loader.name,loader);m=importlib.util.module_from_spec(spec);loader.exec_module(m)
c,members,sha=m.load_catalog();A=members['msp/MSMS-Pos-MetaboBASE'];B=members['msp/MSMS-Neg-MassBankEU']
def snap(root):return {str(f.relative_to(root)):hashlib.sha256(f.read_bytes()).hexdigest() for f in root.rglob('*') if f.is_file()}
def run(label,root,member,extra=(),success=True):
    r=subprocess.run(['msdial-resources','install','--root',str(root),'--member',member['id'],'--source-dir',str(sources),*extra],capture_output=True,text=True,timeout=60)
    (out/(label+'.log')).write_text(r.stdout+r.stderr)
    assert (r.returncode==0)==success,(label,r.stdout,r.stderr)
    rows.append(dict(label=label,exit=r.returncode,passed=True));return r
root=out/'private-parent/shared-root';root.mkdir(parents=True,mode=0o755)
parent=root.parent;parent.chmod(0o700)
mask=os.umask(0o077)
try:run('strict-umask-install',root,A)
finally:os.umask(mask)
for d in (root,root/'members',root/'members/msp',root/'members'/A['id']):assert d.stat().st_mode&0o777==0o755,str(d)
for f in (root/'members'/A['id']).iterdir():assert f.stat().st_mode&0o777==0o644,str(f)
assert (root/'ROOT.json').stat().st_mode&0o777==0o644
assert parent.stat().st_mode&0o777==0o700,'existing private parent chmodded'
assert (root/'.cache').stat().st_mode&0o777==0o700
assert (root/'.staging').stat().st_mode&0o777==0o700
old=snap(root/'members')
r=run('insufficient-space',root,B,['--reserve-bytes','1000000000000000000'],False)
assert 'insufficient free space' in r.stderr
assert snap(root/'members')==old and not (root/'.cache'/(B['md5']+'.part')).exists()
assert not list((root/'.staging').iterdir())
run('space-recovery',root,B);complete=snap(root/'members')
assert all(complete[k]==v for k,v in old.items())
run('space-idempotent',root,B,['--reserve-bytes','1000000000000000000'])
assert snap(root/'members')==complete

# 精确空间算法单测：设备号和可用量只在此处替换，不替代上面的真实 wrapper 失败/恢复证据。
class FakePath:
    def __init__(self,name,dev):self.name=name;self.dev=dev
    def stat(self):return SimpleNamespace(st_dev=self.dev)
    def __truediv__(self,x):return Path('/nonexistent-msdial-space-contract')/self.name/x
    def __str__(self):return self.name
for same in (True,False):
    rootp=FakePath('root',1);cache=FakePath('cache',1 if same else 2);seen=[]
    def usage(path):seen.append(path.name);return SimpleNamespace(free=10**12)
    with patch.object(m.os,'statvfs',return_value=SimpleNamespace(f_frsize=4096)),patch.object(m.shutil,'disk_usage',usage),patch.object(m,'lexists',return_value=False):
        m.preflight_space(rootp,cache,A,1024)
    assert len(seen)==(1 if same else 2)
    needed=((A['size']+4095)//4096)*4096*(2 if same else 1)+65536+1024
    with patch.object(m.os,'statvfs',return_value=SimpleNamespace(f_frsize=4096)),patch.object(m.shutil,'disk_usage',return_value=SimpleNamespace(free=needed-1)),patch.object(m,'lexists',return_value=False):
        try:m.preflight_space(rootp,cache,A,1024)
        except ValueError as error:assert 'insufficient free space' in str(error)
        else:raise AssertionError('capacity underestimate')
    rows.append(dict(label='same-fs-space' if same else 'separate-fs-space',passed=True,kind='unit'))
(out/'receipt.json').write_text(json.dumps(rows,indent=2))
print('PASS resource contracts',len(rows))
