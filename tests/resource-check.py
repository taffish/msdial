#!/usr/bin/env python3
"""在真实 wrapper 内测试实际 installer 子进程；只使用调用方的私有测试目录。"""
import ctypes, fcntl, hashlib, json, os, select, shutil, signal, struct, subprocess, sys, time
from pathlib import Path

base=Path(sys.argv[1]).resolve(); sources=Path(sys.argv[2]).resolve()
base.mkdir(mode=0o700,parents=True,exist_ok=False)
catalog=json.loads(Path('/opt/msdial/share/resources.json').read_text())
items={x['id']:x for x in catalog['members']}
A='msp/MSMS-Pos-MetaboBASE'; B='msp/MSMS-Neg-MassBankEU'; rows=[]
def cmd(root,member=A):
    return ['msdial-resources','install','--root',str(root),'--member',member,'--source-dir',str(sources)]
def run(label,argv,ok=True):
    r=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=90)
    (base/(label+'.log')).write_text(r.stdout)
    passed=(r.returncode==0) if ok else (r.returncode!=0)
    rows.append(dict(label=label,exit=r.returncode,passed=passed)); save()
    assert passed,(label,r.stdout)
    return r.stdout
def save(): (base/'receipt.json').write_text(json.dumps(rows,indent=2)+'\n')
def snapshot(path):
    return {str(p.relative_to(path)):hashlib.sha256(p.read_bytes()).hexdigest() for p in path.rglob('*') if p.is_file()}
root=base/'installed'
run('install',cmd(root)); before=snapshot(root/'members')
assert 'already installed' in run('idempotent',cmd(root)); assert before==snapshot(root/'members')
run('verify',['msdial-resources','verify','--root',str(root),'--member',A])
with (root/'.install.lock').open('r+') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    run('concurrent-lock',cmd(root,B),False)
assert before==snapshot(root/'members')
run('lock-released',cmd(root))
# A corrupt sibling must block both installation and reuse, including direct
# helper calls with auto-discovery disabled. Keep the bad file for diagnosis.
ready=root/'members'/A/'READY'; previous=ready.read_bytes()
ready.write_bytes(b'corrupt receipt\n')
bad=snapshot(root/'members')
for name,argv in [('add',cmd(root,B)),('reuse',cmd(root)),('path',['msdial-resources','path','--root',str(root),'--member',A])]:
    assert 'resource receipt mismatch' in run('corrupt-library-'+name,argv,False)
    assert snapshot(root/'members')==bad and not (root/'members'/B).exists()
ready.write_bytes(previous);assert snapshot(root/'members')==before
run('second-member',cmd(root,B)); assert len(list((root/'members/msp').iterdir()))==2
assert all(snapshot(root/'members')[k]==v for k,v in before.items())
for label,size in [('zero-partial',0),('prefix-partial',99)]:
    trial=base/label; trial.mkdir(); cache=base/(label+'-cache');cache.mkdir(mode=0o700)
    (cache/(items[A]['md5']+'.part')).write_bytes((sources/items[A]['file']).read_bytes()[:size])
    run(label,cmd(trial)+['--cache',str(cache)])
    assert not (cache/(items[A]['md5']+'.part')).exists()
    run(label+'-reuse',cmd(trial)+['--cache',str(cache)])
for label,kind in [('bad-prefix','bad'),('dangling-partial','symlink'),('hardlink-partial','hardlink')]:
    cache=base/(label+'-cache');cache.mkdir(mode=0o700); part=cache/(items[A]['md5']+'.part')
    if kind=='bad':part.write_bytes(b'wrong')
    elif kind=='symlink':part.symlink_to(base/'absent')
    else:
        # Create both names on the test volume; the original may be a distinct
        # read-only filesystem. Never change the link count of a real input.
        sentinel=cache/'unrelated';sentinel.write_bytes(b'must survive')
        os.link(sentinel,part)
    run(label,cmd(base/label)+['--cache',str(cache)],False)
    assert os.path.lexists(part)
    if kind=='hardlink':assert sentinel.read_bytes()==b'must survive' and os.path.samefile(sentinel,part)
    run(label+'-recovery',cmd(base/label)+['--cache',str(base/(label+'-new-cache'))])
old=snapshot(root/'members'); broken=base/'broken-root';broken.symlink_to(base/'missing-root')
run('dangling-root',cmd(broken),False); assert broken.is_symlink()
dest=root/'members/msp'/items[A]['id'].split('/')[1]
backup=base/'saved-member';dest.rename(backup);dest.symlink_to(base/'missing-member',target_is_directory=True)
run('dangling-member',cmd(root),False);assert dest.is_symlink();dest.unlink();backup.rename(dest)
payload=dest/items[A]['file'];payload.write_bytes(payload.read_bytes()+b'corrupt')
run('invalid-existing',cmd(root),False);assert payload.read_bytes().endswith(b'corrupt')
payload.write_bytes((sources/items[A]['file']).read_bytes());assert snapshot(root/'members')==old
run('invalid-existing-recovered',cmd(root))

# inotify observes the real subprocess's filesystem boundary; production code has no test hooks.
libc=ctypes.CDLL(None,use_errno=True)
for label,sig,phase in [('early-int',signal.SIGINT,'root'),('stage-term',signal.SIGTERM,'stage')]:
    accepted=False
    for attempt in range(8):
        trial=base/(label+'-'+str(attempt));run(label+'-prepare-'+str(attempt),cmd(trial))
        old=snapshot(trial/'members')
        watch=trial if phase=='root' else trial/'.staging'
        fd=libc.inotify_init1(os.O_NONBLOCK|os.O_CLOEXEC);assert fd>=0
        assert libc.inotify_add_watch(fd,os.fsencode(watch),0x100|0x8)>=0
        with (base/(label+'-'+str(attempt)+'.log')).open('w') as log:
            process=subprocess.Popen(cmd(trial,B),stdout=log,stderr=subprocess.STDOUT)
            deadline=time.monotonic()+30; sent=False
            # Early boundary: new member family is already present, so watch its new cache file instead.
            if phase=='root':
                libc.inotify_add_watch(fd,os.fsencode(trial/'.cache'),0x100)
            while process.poll() is None and time.monotonic()<deadline:
                if select.select([fd],[],[],.01)[0]:
                    raw=os.read(fd,65536); offset=0
                    while offset+16<=len(raw):
                        wd,mask,cookie,n=struct.unpack_from('iIII',raw,offset)
                        name=raw[offset+16:offset+16+n].split(b'\0')[0].decode();offset+=16+n
                        if (phase=='stage' and name.startswith('member-')) or (phase=='root' and name.endswith('.part')):
                            try: process.send_signal(sig);sent=True
                            except ProcessLookupError: pass
                            break
                    if sent:break
            try: rc=process.wait(timeout=20)
            except subprocess.TimeoutExpired: process.kill();process.wait();raise
        os.close(fd)
        assert all(snapshot(trial/'members')[k]==v for k,v in old.items()),'old member changed'
        assert not list((trial/'.staging').iterdir()),'abandoned staging directory'
        if sent and rc==128+sig:
            assert not (trial/'members'/B).exists(),'interruption arrived after commit'
            rows.append(dict(label=label,exit=rc,passed=True,boundary=phase,attempt=attempt));save()
            run(label+'-recover',cmd(trial,B));run(label+'-idempotent',cmd(trial,B));accepted=True;break
        assert rc==0,(label,rc)
    assert accepted,'signal boundary was not observed; do not claim interruption PASS'
print('PASS resources: fixed members, idempotence, partials, invalid links, interruption, recovery, old-resource preservation')
