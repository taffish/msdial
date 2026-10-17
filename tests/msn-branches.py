#!/usr/bin/env python3
"""覆盖补丁涉及的四个 MSN 路由及异常退出；不改上游计算实现。"""
import hashlib,json,shutil,subprocess
from pathlib import Path
root=Path('msn-branches');root.mkdir();data=Path('/opt/msdial/share/testdata');rows=[]
inputs=root/'inputs';inputs.mkdir();shutil.copy2(data/'input.msp',inputs/'a.msp');shutil.copy2(data/'input.msp',inputs/'b.msp')
def run(label,args,expected=0):
    p=subprocess.run(['MSDIALCUI','msn',*args,'-m',str(data/'method.txt')],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=60)
    (root/(label+'.log')).write_text(p.stdout);assert p.returncode==expected,(label,p.returncode,p.stdout)
    rows.append(dict(label=label,exit=p.returncode,passed=True))
run('one',['-i',str(inputs/'a.msp'),'-o',str(root/'one.edge')]);assert 'smoke-a\tsmoke-b\t1\t3' in (root/'one.edge').read_text()
run('target',['-i',str(inputs/'a.msp'),'-t',str(inputs/'b.msp'),'-o',str(root/'target.edge')]);assert (root/'target.edge').stat().st_size>50
run('directory',['-i',str(inputs),'-o',str(root/'directory')]);pairs=list((root/'directory').glob('*.pairs'));assert pairs and all(x.stat().st_size>0 for x in pairs)
before={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in pairs}
run('directory-reuse',['-i',str(inputs),'-o',str(root/'directory')]);assert before=={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in pairs}
run('all-edges',['-i',str(inputs),'-o',str(root/'all-edges'),'-a']);assert list((root/'all-edges').glob('*.pairs'))
run('caught-output-error',['-i',str(inputs/'a.msp'),'-o',str(root/'missing/failed.edge')],1)
run('missing-input',['-i',str(root/'missing.msp'),'-o',str(root/'failed.edge')],1)
run('invalid-ionmode',['-i',str(inputs/'a.msp'),'-o',str(root/'failed.edge'),'-ionmode','invalid'],1)
(root/'receipt.json').write_text(json.dumps(rows,indent=2));print('PASS all MSN CLI branches and failures',len(rows))
