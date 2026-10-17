#!/usr/bin/env python3
"""原始发现逻辑的隔离等效契约：仅将两个系统前缀映射到私有目录，不改生产路径。"""
import argparse, hashlib, json, os, shutil, subprocess, tempfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--main',type=Path,required=True);p.add_argument('--prepared',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
original=a.main.read_text();pre=original.split('# End host-only selection.',1)[0].removeprefix('<shell>')
suffix='taffish/databases/msdial/zenodo-10951913-11399747';rows=[]
def case(name,roots,expected,extra=None,broken=None):
    base=out/name;base.mkdir()
    locations={'personal':base/'xdg'/suffix,'home':base/'home/.local/share'/suffix,'usr':base/'usr-local/share'/suffix,'opt':base/'opt-taffish/databases/msdial/zenodo-10951913-11399747','explicit':base/'explicit'}
    for key in roots:
        dest=locations[key];dest.parent.mkdir(parents=True,exist_ok=True);shutil.copytree(a.prepared,dest)
    if broken:
        path=locations[broken];path.parent.mkdir(parents=True,exist_ok=True)
        if path.exists():shutil.rmtree(path)
        path.symlink_to(base/'nonexistent',target_is_directory=True)
    shell=pre.replace('/usr/local/share/taffish/',str(base/'usr-local/share/taffish')+'/').replace('/opt/taffish/databases/msdial/',str(base/'opt-taffish/databases/msdial')+'/')
    script=base/'probe.sh';script.write_text(shell+'\nprintf "SELECTED=%s\\n" "$taf_msdial_data"\n')
    env={'PATH':os.environ['PATH'],'HOME':str(base/'home'),'XDG_DATA_HOME':str(base/'xdg')}
    for k,v in (extra or {}).items():
        if v is None:env.pop(k,None)
        else:env[k]=str(locations[v[1:]]) if v.startswith('@') else v
    r=subprocess.run(['sh',str(script)],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    (base/'output.log').write_text(r.stdout)
    ok=r.returncode==64 if expected=='FAIL' else r.returncode==0 and ('SELECTED='+('' if expected=='none' else str(locations[expected]))) in r.stdout
    rows.append(dict(case=name,exit=r.returncode,expected=expected,passed=ok,original_main_sha256=hashlib.sha256(original.encode()).hexdigest(),system_paths='isolated prefix substitution only'))
    (out/'receipt.json').write_text(json.dumps(rows,indent=2));assert ok,(name,r.stdout)
case('no-resources',[],'none')
case('personal-only',['personal'],'personal')
case('home-fallback',['home'],'home',{'XDG_DATA_HOME':None})
case('system-usr',['usr'],'usr');case('system-opt',['opt'],'opt')
case('personal-priority',['personal','usr','opt'],'personal')
case('usr-priority',['usr','opt'],'usr')
case('override-priority',['explicit','personal','usr','opt'],'explicit',{'TAFFISH_MSDIAL_LIBRARY_PATH':'@explicit'})
case('empty-override',['personal'],'FAIL',{'TAFFISH_MSDIAL_LIBRARY_PATH':''})
case('absent-override',['personal'],'FAIL',{'TAFFISH_MSDIAL_LIBRARY_PATH':'@explicit'})
case('bad-personal-no-fallback',['usr','opt'],'FAIL',broken='personal')
case('bad-system-no-fallback',['opt'],'FAIL',broken='usr')
case('bad-explicit-no-fallback',['personal'],'FAIL',{'TAFFISH_MSDIAL_LIBRARY_PATH':'@explicit'},broken='explicit')
case('disabled-all',['personal','usr','opt'],'none',{'TAFFISH_MSDIAL_LIBRARY_AUTO_MOUNT':'0'})
case('disabled-invalid-override',['personal'],'none',{'TAFFISH_MSDIAL_LIBRARY_AUTO_MOUNT':'0','TAFFISH_MSDIAL_LIBRARY_PATH':''})
case('invalid-switch',[],'FAIL',{'TAFFISH_MSDIAL_LIBRARY_AUTO_MOUNT':'false'})
case('empty-install',[],'FAIL',{'TAFFISH_MSDIAL_LIBRARY_INSTALL_ROOT':''})
case('absent-install',[],'FAIL',{'TAFFISH_MSDIAL_LIBRARY_INSTALL_ROOT':'@explicit'})
case('install-bypasses-discovery',['explicit'],'none',{'TAFFISH_MSDIAL_LIBRARY_INSTALL_ROOT':'@explicit','TAFFISH_MSDIAL_LIBRARY_PATH':''})
print('PASS discovery',len(rows))
