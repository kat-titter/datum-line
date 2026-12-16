"""Compare raw DNA and AGP pixel values for the matched pair and a second well on every plate."""
import argparse
import csv
import gzip
import hashlib
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
BASE='https://cellpainting-gallery.s3.amazonaws.com/cpg0016-jump/source_2'
BATCHES=('20210726_Batch_7','20210830_Batch_11')
CHANNELS=('DNA','AGP')

def download(url, filename):
    if not filename.exists():
        tmp=filename.with_suffix('.part')
        subprocess.run(['curl','-sSfL','--max-time','70','--retry','2',url,'-o',str(tmp)],check=True)
        tmp.replace(filename)
    return filename

def read_manifest(batch,plate,cache):
    url=f'{BASE}/workspace/load_data_csv/{batch}/{plate}/load_data.csv'
    with download(url,cache/(plate+'.csv')).open() as f:
        data=[r for r in csv.DictReader(f) if r['Metadata_Well'] in ('A02','C04') and int(r['Metadata_Site'])==1]
    assert len(data)==2
    for r in data:
        assert [r['Metadata_Source'],r['Metadata_Batch'],r['Metadata_Plate']]==['source_2',batch,plate]
    return {r['Metadata_Well']:r for r in data}

def measure(batch,plate,well,channel,row,cache):
    url=row['URL_Orig'+channel].replace('s3://cellpainting-gallery/', 'https://cellpainting-gallery.s3.amazonaws.com/')
    assert url.startswith(f'{BASE}/images/{batch}/images/{plate}/')
    path=download(url,cache/url.split('/')[-1])
    with Image.open(path) as im:
        a=np.array(im)
    assert a.shape==(996,996) and a.dtype==np.uint16
    q05,q50,q998=np.percentile(a,[5,50,99.8])
    return dict(batch=batch,plate=plate,well=well,site=1,channel=channel,
                mean=float(a.mean()),p05=float(q05),median=float(q50),p998=float(q998),
                sha256=hashlib.sha256(path.read_bytes()).hexdigest(),url=url)

def run(root,cache,out):
    cache.mkdir(exist_ok=True,parents=True)
    counts=list(csv.DictReader((root/'results/cell-count-1053600681.csv').read_text().splitlines()))
    ids=sorted((r['batch'],r['plate'],int(r['n_wells'])) for r in counts if r['batch'] in BATCHES)
    assert len(ids)==23
    needed={(p,w) for _,p,n in ids for w in (('A02','C04') if n==384 else ('A02',))}
    with gzip.open(root/'metadata/well.csv.gz','rt') as f:
        controls={(r['Metadata_Plate'],r['Metadata_Well']) for r in csv.DictReader(f)
                  if r['Metadata_Source']=='source_2' and r['Metadata_JCP2022']=='JCP2022_033924'}
    assert needed <= controls
    with ThreadPoolExecutor(max_workers=6) as ex:
        manifests={(b,p):ex.submit(read_manifest,b,p,cache) for b,p,_ in ids}
        tasks=[]
        for b,p,n in ids:
            fields=manifests[b,p].result()
            for well in (('A02','C04') if n==384 else ('A02',)):
                for ch in CHANNELS:
                    tasks.append(ex.submit(measure,b,p,well,ch,fields[well],cache))
        rows=[t.result() for t in tasks]
    # The two primary fields must match the sources of the published composites byte for byte.
    source=json.loads((root/'figures/assets/lab2/fields.json').read_text())
    expected={(field['plate'],field['well'],field['site'],ch):d['sha256']
              for field in source['fields'] for ch,d in field['channels'].items()}
    assert expected=={(r['plate'],r['well'],r['site'],r['channel']):r['sha256']
                      for r in rows if r['well']=='C04'}
    with out.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    for well in ['C04','A02']:
        for ch in CHANNELS:
            for metric in ['mean','p05','median','p998']:
                values=[[r[metric] for r in rows if (r['batch'],r['well'],r['channel'])==(b,well,ch)] for b in BATCHES]
                assert list(map(len,values))==([1,1] if well=='C04' else [18,5])
                a,b=map(np.mean,values)
                print(well,ch,metric,'%.3f to %.3f, %.3fx'%(a,b,b/a),'ranges', [tuple(round(x,2) for x in (min(g),max(g)))for g in values])

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache',type=Path,default=ROOT/'cache/lab2-raw')
    parser.add_argument('--output',type=Path,default=Path(__file__).with_name('lab2_intensity.csv'))
    args=parser.parse_args()
    run(ROOT,args.cache,args.output)
