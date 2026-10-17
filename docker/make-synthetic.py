#!/usr/bin/env python3
"""生成纯合成 mzML，用于封装主流程验证；不是研究样本。"""
import base64
import math
from pathlib import Path
import struct
import sys
import xml.etree.ElementTree as E

NS = 'http://psi.hupo.org/ms/mzml'
E.register_namespace('', NS)
def node(parent, tag, **attrs):
    return E.SubElement(parent, '{'+NS+'}'+tag, {k:str(v) for k,v in attrs.items()})
def cv(parent, acc, name, value='', **attrs):
    return node(parent, 'cvParam', cvRef='MS', accession=acc, name=name, value=value, **attrs)
def binary(parent, values, mass=False):
    encoded = base64.b64encode(struct.pack('<'+'d'*len(values), *values)).decode()
    a = node(parent, 'binaryDataArray', encodedLength=len(encoded))
    cv(a, 'MS:1000523', '64-bit float')
    cv(a, 'MS:1000576', 'no compression')
    cv(a, 'MS:1000514' if mass else 'MS:1000515', 'm/z array' if mass else 'intensity array',
       unitCvRef='MS', unitAccession='MS:1000040' if mass else 'MS:1000131',
       unitName='m/z' if mass else 'number of detector counts')
    node(a, 'binary').text = encoded

dest = Path(sys.argv[1])
dest.mkdir(parents=True, exist_ok=True)
for rep in range(2):
    root = E.Element('{'+NS+'}mzML', {'version':'1.1.0', 'id':f'taffish-synthetic-{rep}'})
    cvs = node(root, 'cvList', count=2)
    node(cvs,'cv',id='MS',fullName='PSI-MS',version='4.1.0',URI='https://purl.obolibrary.org/obo/ms.obo')
    node(cvs,'cv',id='UO',fullName='Unit Ontology',version='1',URI='https://purl.obolibrary.org/obo/uo.obo')
    fd = node(root,'fileDescription'); content = node(fd,'fileContent')
    cv(content,'MS:1000579','MS1 spectrum'); cv(content,'MS:1000580','MSn spectrum')
    swl=node(root,'softwareList',count=1); sw=node(swl,'software',id='synthetic',version='1')
    cv(sw,'MS:1000799','custom unreleased software tool','TAFFISH synthetic fixture')
    il=node(root,'instrumentConfigurationList',count=1); ins=node(il,'instrumentConfiguration',id='IC1')
    cv(ins,'MS:1000031','instrument model')
    comps=node(ins,'componentList',count=3)
    cv(node(comps,'source',order=1),'MS:1000073','electrospray ionization')
    cv(node(comps,'analyzer',order=2),'MS:1000084','time-of-flight')
    cv(node(comps,'detector',order=3),'MS:1000253','electron multiplier')
    dpl=node(root,'dataProcessingList',count=1); dp=node(dpl,'dataProcessing',id='DP1')
    cv(node(dp,'processingMethod',order=0,softwareRef='synthetic'),'MS:1000544','Conversion to mzML')
    run=node(root,'run',id=f'synthetic{rep}',defaultInstrumentConfigurationRef='IC1')
    sl=node(run,'spectrumList',count=122,defaultDataProcessingRef='DP1')
    for i in range(61):
        peak = 100000*math.exp(-((i-30-rep*.2)/7)**2)
        for level in (1,2):
            ix=i*2+level-1
            mz=[100.,150.,200.,201.0033548,250.] if level==1 else [50.,75.,90.]
            vals=[100+peak*.4,100.,100+peak,20+peak*.1,50.] if level==1 else [peak*.7+10,peak*.5+10,peak*.3+10]
            sp=node(sl,'spectrum',index=ix,id=f'scan={ix+1}',defaultArrayLength=len(mz))
            cv(sp,'MS:1000511','ms level',level); cv(sp,'MS:1000127','centroid spectrum')
            cv(sp,'MS:1000130','positive scan'); cv(sp,'MS:1000285','total ion current',sum(vals))
            cv(sp,'MS:1000528','lowest observed m/z',min(mz)); cv(sp,'MS:1000527','highest observed m/z',max(mz))
            scans=node(sp,'scanList',count=1); cv(scans,'MS:1000795','no combination')
            scan=node(scans,'scan',instrumentConfigurationRef='IC1')
            cv(scan,'MS:1000016','scan start time',i*2+(level-1)*.1,unitCvRef='UO',unitAccession='UO:0000010',unitName='second')
            if level==2:
                pre=node(node(sp,'precursorList',count=1),'precursor',spectrumRef=f'scan={ix}')
                iso=node(pre,'isolationWindow'); cv(iso,'MS:1000827','isolation window target m/z',200)
                cv(iso,'MS:1000828','isolation window lower offset',.5); cv(iso,'MS:1000829','isolation window upper offset',.5)
                ion=node(node(pre,'selectedIonList',count=1),'selectedIon')
                cv(ion,'MS:1000744','selected ion m/z',200); cv(ion,'MS:1000041','charge state',1)
                cv(node(pre,'activation'),'MS:1000133','collision-induced dissociation')
            arrays=node(sp,'binaryDataArrayList',count=2); binary(arrays,mz,True); binary(arrays,vals)
    E.ElementTree(root).write(dest/f'synthetic-{rep}.mzML',encoding='utf-8',xml_declaration=True)
