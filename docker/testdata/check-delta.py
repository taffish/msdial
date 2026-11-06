"""Compare the same synthetic inputs with and without the released exclusion key."""
import csv, json, shutil, subprocess, sys
from pathlib import Path
root=Path(sys.argv[1]);root.mkdir()
cmd='MSDIALCUI'
data=Path('/opt/msdial/share/testdata')
def run(label,args,ok=True):
    result=subprocess.run([cmd,*map(str,args)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=120)
    if (result.returncode==0)!=ok:
        print(label, result.stdout.decode(errors='replace')[-1800:],file=sys.stderr)
        raise SystemExit(result.returncode or 1)
    return result.stdout.decode()
template=root/'template negative.txt'
run('template',['template','lcms','--ionmode','Negative','-o',template]); text=template.read_text()
assert 'Exclude mass list' in text and 'Negative' in text
template.write_text('keep this file')
run('template-no-overwrite',['template','lcms','-o',template],False)
assert template.read_text()=='keep this file'
run('template-force',['template','lcms','--force','-o',template])
for mode in ('gcms','dims','imms','lcimms'):
    assert len(run('template-'+mode,['template',mode]))>300
run('removed-capabilities',['capabilities'],False)
for section in ('normalize','rtcorrection'):
    assert 'Usage:' in run(section+'-help',[section,'--help'])
peaks={}
for variant in ('control','exclude'):
    raw=root/(variant+'-raw');raw.mkdir();out=root/(variant+'-out');out.mkdir()
    for path in (data/'synthetic').glob('*.mzML'):shutil.copy(path,raw)
    method=root/(variant+'.txt');method.write_text((data/'lcms-method.txt').read_text()+('\nExclude mass list: 200 0.05\n' if variant=='exclude' else ''))
    run(variant,['lcms','-i',raw,'-o',out,'-m',method,'-p'])
    tables=sorted(out.glob('*.mdpeak'));assert len(tables)==2,(variant,list(out.iterdir()))
    peaks[variant]=[]
    for table in tables:
        with table.open() as stream:peaks[variant].append([float(row['Precursor m/z']) for row in csv.DictReader(stream,delimiter='\t')])
    assert len(list(out.glob('*.mdproject')))==1
for c,t in zip(peaks['control'],peaks['exclude']):
    assert any(abs(x-200)<0.001 for x in c) and all(abs(x-200)>=0.05 for x in t) and len(t)>0,(c,t)
(root/'delta.json').write_text(json.dumps(peaks,indent=2)+'\n')
print('PASS templates, non-overwrite, removed command, paired exclusion and control: '+str(peaks))
