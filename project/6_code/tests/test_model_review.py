"""Review export must preserve original labels/predictions and require explicit review."""
from pathlib import Path
import sys
import tempfile
import pandas as pd

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import make_gray_dispute_review as review


def main():
    original=pd.DataFrame([dict(label_id='GR-0001',label='DCA',comment='',label_before='DCA',comment_before='',
        repeat_label='LC',model_rgb='LC',model_gray='PB',review_method='model-assisted',labeller_name='',date='')])
    pending=original.copy();pending['label']=''
    assert review.validate_review(original,pending)==0
    confirmed=pending.copy();confirmed.loc[0,['label','labeller_name','date']]=['DCA','Matthew','2026-11-07']
    assert review.validate_review(original,confirmed)==1
    changed=confirmed.copy();changed.loc[0,'label']='PB'
    assert review.validate_review(original,changed)==1
    for column in ['label_before','model_rgb','model_gray']:
        tampered=confirmed.copy();tampered.loc[0,column]='UNSURE'
        try:review.validate_review(original,tampered)
        except ValueError:pass
        else:raise AssertionError('Changed immutable '+column)
    unsure=confirmed.copy();unsure.loc[0,'label']='UNSURE'
    try:review.validate_review(original,unsure)
    except ValueError:pass
    else:raise AssertionError('UNSURE without reason accepted')
    unsure.loc[0,'comment']='Cannot distinguish live tissue from algae'
    assert review.validate_review(original,unsure)==1
    with tempfile.TemporaryDirectory() as folder:
        saved_root,saved_package=review.ROOT,review.PACKAGE
        try:
            review.ROOT=Path(folder);review.PACKAGE=Path(folder)/'package';review.PACKAGE.mkdir()
            (Path(folder)/'ops/work/backups').mkdir(parents=True)
            original.to_csv(review.PACKAGE/'labels_A.csv',index=False)
            before=(review.PACKAGE/'labels_A.csv').read_bytes()
            sheet=Path(folder)/'app/sheets/reviewmodels';sheet.mkdir(parents=True)
            changed.to_csv(sheet/'labels_A.csv',index=False)
            review.collect(Path(folder)/'app')
            assert (review.PACKAGE/'labels_A.csv').read_bytes()==before
            got=pd.read_csv(review.PACKAGE/'labels_A_model_assisted_review.csv')
            assert got.loc[0,'label']=='PB' and got.loc[0,'label_before']=='DCA'
        finally:review.ROOT,review.PACKAGE=saved_root,saved_package
    print('Review confirmation, immutable metadata, UNSURE handling and separate export: PASS')


if __name__=='__main__':main()
