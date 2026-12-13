"""Remove Batch 9 membership/copies from Batch 8, as explicitly requested by Rai.

No mixed Batch 8 backup/archive is created. All 732 crops/labels must already be
verified in Batch 9 before any Batch 8 copy is removed. --apply performs changes.
"""
from pathlib import Path
import argparse
import hashlib
import json

import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
S2=ROOT/'data/stage2-crops'
PKG=ROOT/'data/Stage2-Labelling'
APP=ROOT/'webapp/simpleAnnotation'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def within(path):
    resolved=path.resolve()
    assert resolved.is_relative_to(ROOT.resolve()),f'Path outside V2: {resolved}'
    return resolved


def transfer(source,destination):
    source,destination=within(source),within(destination)
    if not source.exists():return
    destination.parent.mkdir(parents=True,exist_ok=True)
    if destination.exists():
        assert sha(source)==sha(destination),'Destination differs; not removed'
        source.unlink()
    else:source.rename(destination)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--apply',action='store_true');args=ap.parse_args()
    b8,b9=S2/'batch8',S2/'batch9'
    c8=pd.read_csv(b8/'crops.csv');c9=pd.read_csv(b9/'crops.csv')
    key8=pd.read_csv(b8/'batch8_key.csv').fillna('');key9=pd.read_csv(b9/'batch9_key.csv').fillna('')
    sheet8=pd.read_csv(PKG/'Batch-8/labels_A.csv',dtype=str).fillna('')
    sheet9=pd.read_csv(PKG/'Batch-9/labels_A.csv',dtype=str).fillna('')
    assert len(key9)==len(c9)==len(sheet9)==732 and key9.crop_id.is_unique
    assert set(key9.crop_id)==set(c9.crop_id) and set(key9.label_id)==set(sheet9.label_id)
    assert key9.set_index('label_id').label.to_dict()==sheet9.set_index('label_id').label.to_dict()
    assert key9.label.value_counts().to_dict()=={'LC':413,'OTHERS':319}
    ids9=set(key9.crop_id);labels9=set(key9.label_id)
    retained=c8[~c8.crop_id.isin(ids9)].copy()
    assert len(retained)==1268 and retained.crop_id.is_unique
    keepkey=key8[(key8.kind=='new') & ~key8.crop_id.isin(ids9)].copy()
    assert len(keepkey)==1268 and set(keepkey.crop_id)==set(retained.crop_id)
    keptsheet=sheet8[sheet8.label_id.isin(keepkey.label_id)].copy()
    assert len(keptsheet)==1268 and keptsheet.label.value_counts().to_dict()=={'DC':535,'PB':487,'DCA':246}
    # Validate every destination and original annotation before any deletion/move/write.
    for row in key9.itertuples():
        destination=within(b9/'crops'/(row.crop_id+'.jpg'))
        assert destination.exists()
        want=c9.set_index('crop_id').loc[row.crop_id,'sha256']
        assert sha(destination)==want
        old=b8/'crops'/(row.crop_id+'.jpg')
        if old.exists():assert sha(old)==want
    original9=sheet8[sheet8.label_id.isin(labels9)].sort_values('label_id').reset_index(drop=True)
    if len(original9):
        pd.testing.assert_frame_equal(original9,sheet9.sort_values('label_id').reset_index(drop=True))
    for row in key9.itertuples():
        for source,destination in [
            (b8/'_views'/(row.crop_id+'.jpg'),b9/'_views'/(row.crop_id+'.jpg')),
            (PKG/'Batch-8/Labeller-A'/(row.label_id+'.jpg'),PKG/'Batch-9/Labeller-A'/(row.label_id+'.jpg')),
            (APP/'src/assets/stage2/batch8/A'/(row.label_id+'.jpg'),APP/'src/assets/stage2/batch9/A'/(row.label_id+'.jpg')),
        ]:
            within(source);within(destination)
            if source.exists() and destination.exists():assert sha(source)==sha(destination)
    summary=dict(batch8=1268,batch8_labels=keptsheet.label.value_counts().to_dict(),batch9=732,
        batch9_labels=key9.label.value_counts().to_dict(),crop_overlap=0,mixed_batch8_archive_created=False)
    if not args.apply:
        print(json.dumps(summary,indent=2));print('Dry run only; use --apply');return
    # Rewrite current Batch 8 membership; Batch 9 membership is already correct.
    retained.to_csv(within(b8/'crops.csv'),index=False)
    keepkey.to_csv(within(b8/'batch8_key.csv'),index=False)
    unclear=key8[key8.kind=='unclear']
    if len(unclear):unclear.to_csv(within(PKG/'Batch-8U/key.csv'),index=False)
    keptsheet.to_csv(within(PKG/'Batch-8/labels_A.csv'),index=False)
    # Partition both completed and untouched app records; do not preserve a mixed copy.
    for filename in ['labels_A.csv','labels_A.untouched.csv']:
        source=APP/'sheets/batch8'/filename
        if source.exists():
            d=pd.read_csv(source,dtype=str).fillna('')
            moved=d[d.label_id.isin(labels9)]
            destination=within(APP/'sheets/batch9'/filename);destination.parent.mkdir(parents=True,exist_ok=True)
            if destination.exists():
                existing=pd.read_csv(destination,dtype=str).fillna('')
                if len(moved):
                    pd.testing.assert_frame_equal(existing.sort_values('label_id').reset_index(drop=True),moved.sort_values('label_id').reset_index(drop=True))
                else:
                    assert set(existing.label_id)==labels9,'Existing Batch 9 sheet has different IDs'
            else:moved.to_csv(destination,index=False)
            d[d.label_id.isin(keepkey.label_id)].to_csv(within(source),index=False)
    for row in key9.itertuples():
        source=within(b8/'crops'/(row.crop_id+'.jpg'))
        if source.exists():
            assert sha(source)==sha(b9/'crops'/(row.crop_id+'.jpg'))
            source.unlink()
        transfer(b8/'_views'/(row.crop_id+'.jpg'),b9/'_views'/(row.crop_id+'.jpg'))
        transfer(PKG/'Batch-8/Labeller-A'/(row.label_id+'.jpg'),PKG/'Batch-9/Labeller-A'/(row.label_id+'.jpg'))
        transfer(APP/'src/assets/stage2/batch8/A'/(row.label_id+'.jpg'),APP/'src/assets/stage2/batch9/A'/(row.label_id+'.jpg'))
    params=dict(amendment='A20',batch='batch8',n_new=1268,labels=summary['batch8_labels'],
        isolation='LC/OTHERS patches and records belong only to batch9; no mixed Batch 8 copy archived.',
        unclear_task='Batch-8U remains separate; its key is data/Stage2-Labelling/Batch-8U/key.csv')
    (b8/'params.json').write_text(json.dumps(params,indent=2),encoding='utf-8')
    (b9/'params.json').write_text(json.dumps(dict(amendment='A20',batch='batch9',n_new=732,labels=summary['batch9_labels'],isolated_from_batch8=True),indent=2),encoding='utf-8')
    for name,count,classes in [('Batch-8',1268,'PB / DC / DCA'),('Batch-9',732,'LC / OTHERS')]:
        (PKG/name/'README.md').write_text(f'# {name}\n\n{count} Matthew-labelled training patches: {classes}.\n'
            'Membership is physically isolated from the other batch. Original label IDs/crop IDs and annotation values are unchanged.\n'
            'Batch 8 contains no Batch 9 patches or label rows. No mixed Batch 8 archive was created.\n',encoding='utf-8')
    assert len(list((b8/'crops').glob('*.jpg')))==1268
    assert len(list((b9/'crops').glob('*.jpg')))==732
    assert not {p.stem for p in (b8/'crops').glob('*.jpg')} & {p.stem for p in (b9/'crops').glob('*.jpg')}
    (ROOT/'ops/results/batch8_batch9_isolation.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
