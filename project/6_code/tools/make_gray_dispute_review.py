"""Prepare/collect a model-visible expert review without changing source labels.

  & $env:THESIS_PY ops/tools/make_gray_dispute_review.py
  & $env:THESIS_PY ops/tools/make_gray_dispute_review.py --collect webapp/simpleAnnotation
"""
from pathlib import Path
from datetime import datetime
import argparse
import hashlib
import json
import shutil

import pandas as pd
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[2]
APP=ROOT/'webapp/simpleAnnotation'
PACKAGE=ROOT/'data/Stage2-Labelling/Review-Model-Disagreements'
TASK='reviewmodels'
CODES={'LC','PB','DC','DCA','OTHERS','UNSURE'}
IMMUTABLE=['label_before','comment_before','repeat_label','model_rgb','model_gray','review_method']


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def source_rows():
    diagnostic=ROOT/'ops/reports/grayscale_label_audit_20261107/validation_diagnostic.csv'
    d=pd.read_csv(diagnostic).fillna('')
    d=d[d.rgb_prediction.ne(d.label) | d.gray_prediction.ne(d.label)].copy()
    assert len(d)==474 and d.crop_id.is_unique and (d.split=='val').all() and (d.status=='used').all()
    current=pd.read_csv(ROOT/'data/stage2-crops/b17s100/labels_consensus.csv').set_index('crop_id')
    assert d.label.equals(d.crop_id.map(current.label))
    assert (d.crop_id.map(current.split)=='val').all()
    roles=pd.read_csv(ROOT/'ops/results/coralnet_photo_roles.csv').set_index('new_relpath')
    assert d.image.isin(roles.index).all()
    assert not (d.image.map(roles.s2_test_partA)|d.image.map(roles.s2_test_partB)).any()
    d=d.sample(frac=1,random_state=20261107).reset_index(drop=True)
    d['label_id']=[f'GR-{i:04d}' for i in range(1,len(d)+1)]
    return d


def reference_sheet(d):
    return pd.DataFrame(dict(label_id=d.label_id,label=d.label,comment='',label_before=d.label,
        comment_before='',repeat_label=d.repeat_label,model_rgb=d.rgb_prediction,model_gray=d.gray_prediction,
        review_method='model-assisted',labeller_name='',date=''))


def validate_review(reference,got):
    reference=reference.fillna('');got=got.fillna('')
    if not set(['label_id','label','comment','labeller_name','date',*IMMUTABLE])<=set(got.columns):
        raise ValueError('Missing review columns')
    if got.label_id.duplicated().any() or set(got.label_id)!=set(reference.label_id):
        raise ValueError('Review IDs differ')
    ref=reference.set_index('label_id').loc[got.label_id]
    for column in IMMUTABLE:
        if got[column].astype(str).tolist()!=ref[column].astype(str).tolist():
            raise ValueError(f'Original review metadata changed: {column}')
    lab=got.label.str.strip().str.upper()
    if not set(lab)-{''}<=CODES:raise ValueError('Unknown label')
    if ((lab=='UNSURE') & got.comment.str.strip().eq('')).any():
        raise ValueError('UNSURE requires a comment')
    done=lab.ne('')
    if done.any() and (got.loc[done,'labeller_name'].str.strip().eq('') | got.loc[done,'date'].str.strip().eq('')).any():
        raise ValueError('Reviewed rows need expert name and date')
    return int(done.sum())


def prepare_sheets():
    reference=pd.read_csv(PACKAGE/'labels_A.csv',dtype=str).fillna('')
    target=APP/f'sheets/{TASK}/labels_A.csv'
    target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists():
        got=pd.read_csv(target,dtype=str).fillna('');validate_review(reference,got)
        print('Preserved existing review sheet',target)
        return
    reference['label']='';reference['comment']=''
    reference.to_csv(target,index=False,lineterminator='\n')


def build():
    d=source_rows();reference=reference_sheet(d)
    if not PACKAGE.exists():
        PACKAGE.mkdir(parents=True)
        reference.to_csv(PACKAGE/'labels_A.csv',index=False)
        d.to_csv(PACKAGE/'key.csv',index=False)
        protocol=dict(date=datetime.now().isoformat(timespec='minutes'),authorized_by='Rai',count=474,
            population='Current S100 validation patches where either RGB or grayscale seed-0 cascade disagrees with the current Matthew reference label.',
            method='Matthew sees his current original label preselected and both model predictions in a bottom-left image overlay; model-assisted review, not blind ground truth. Earlier repeat labels retained privately for provenance only.',
            answers='Separate review sheet. Every crop requires confirmation/change. UNSURE needs explanation.',
            use='No automatic training/validation label changes, score changes or exclusions. Later use requires a separately recorded decision; preserve original key and original scores.',
            tests='No test crops/labels/predictions.',source_labels_sha256=sha(ROOT/'data/stage2-crops/b17s100/labels_consensus.csv'),
            source_diagnostic_sha256=sha(ROOT/'ops/reports/grayscale_label_audit_20261107/validation_diagnostic.csv'))
        (PACKAGE/'REVIEW_PROTOCOL.json').write_text(json.dumps(protocol,indent=2),encoding='utf-8')
    else:
        old=pd.read_csv(PACKAGE/'labels_A.csv',dtype=str).fillna('')
        pd.testing.assert_frame_equal(old,reference.astype(str))
    assets=APP/'src/assets/stage2';views=assets/TASK/'A';views.mkdir(parents=True,exist_ok=True)
    package_views=PACKAGE/'Labeller-A';package_views.mkdir(exist_ok=True)
    full_dir=assets/'full';full_dir.mkdir(exist_ok=True)
    import exif_crop
    sizes={};entries={}
    for row in d.itertuples():
        src=ROOT/'data/Coralnet'/row.image
        fid=hashlib.sha256(('data/Coralnet/'+row.image).encode()).hexdigest()[:12]
        if fid not in sizes:
            with Image.open(src) as original:
                im=original.convert('RGB');factor=min(1,2048/max(im.size))
                im=im.resize((round(im.width*factor),round(im.height*factor)),Image.Resampling.LANCZOS)
                path=full_dir/(fid+'.jpg')
                if not path.exists():exif_crop.save_with_exif(original,im,path,quality=90)
                else:
                    with Image.open(path) as existing:assert existing.size==im.size
                sizes[fid]=dict(w=im.width,h=im.height,scale=factor)
    # The diagnostic intentionally has no box geometry: read only the selected batches' crop metadata.
    metadata=pd.concat([pd.read_csv(ROOT/'data/stage2-crops'/b/'crops.csv') for b in sorted(d.batch.unique())]).set_index('crop_id')
    assert metadata.index.is_unique
    for row in d.itertuples():
        box=metadata.loc[row.crop_id];fid=hashlib.sha256(('data/Coralnet/'+row.image).encode()).hexdigest()[:12]
        scale=sizes[fid]['scale']
        entries[row.label_id]=dict(f=fid,b=[round(float(box[c])*scale,1) for c in ['x1','y1','x2','y2']])
        source=ROOT/row.crop_dir/(row.crop_id+'.jpg')
        target=package_views/(row.label_id+'.jpg')
        if not target.exists():
            with Image.open(source) as opened:
                image=opened.convert('RGB')
                # Show the intended detector box inside the same original-colour crop.
                rect=(float(box.x1-box.cx1),float(box.y1-box.cy1),float(box.x2-box.cx1),float(box.y2-box.cy1))
                ImageDraw.Draw(image).rectangle(rect,outline=(255,40,40),width=max(2,round(max(image.size)/180)))
                exif_crop.save_with_exif(opened,image,target,quality=95)
        destination=views/(row.label_id+'.jpg')
        if destination.exists():assert sha(destination)==sha(target)
        else:shutil.copy2(target,destination)
    manifest=dict(tasks={TASK:dict(title='Model disagreement review',labellers={'A':entries})},
        full={f:{k:v for k,v in size.items() if k!='scale'} for f,size in sizes.items()})
    target=APP/'src/stage2_manifest.json'
    if target.exists():
        backup=ROOT/'ops/work/backups'/f'gray_review_manifest.{datetime.now():%Y%m%d-%H%M%S}.json';shutil.copy2(target,backup)
    target.write_text(json.dumps(manifest,separators=(',',':')),encoding='utf-8')
    prepare_sheets()
    print(f'Review ready: {len(d)} disputed validation crops, {len(sizes)} full photos; no source labels changed.')


def collect(folder,labeller='A'):
    if labeller!='A':raise ValueError('This review is assigned to labeller A')
    reference=pd.read_csv(PACKAGE/'labels_A.csv',dtype=str).fillna('')
    got=pd.read_csv(Path(folder)/f'sheets/{TASK}/labels_A.csv',dtype=str).fillna('')
    done=validate_review(reference,got)
    target=PACKAGE/'labels_A_model_assisted_review.csv'
    if target.exists():
        previous=pd.read_csv(target,dtype=str).fillna('')
        if previous.label.ne('').sum()>done:raise ValueError('Returned review has fewer responses')
        backup=ROOT/'ops/work/backups'/f'gray_review_answers.{datetime.now():%Y%m%d-%H%M%S}.csv';shutil.copy2(target,backup)
    got.to_csv(target,index=False)
    print(f'Collected {done}/{len(got)} model-assisted expert responses into {target}; original labels unchanged.')


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--collect',type=Path);args=ap.parse_args()
    if args.collect:collect(args.collect)
    else:build()
