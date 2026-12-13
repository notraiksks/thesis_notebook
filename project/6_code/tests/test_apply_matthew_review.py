"""Review application must alter only the specified used validation rows."""
from pathlib import Path
import sys
import pandas as pd

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from apply_matthew_model_review import revised_frame


def main():
    base=pd.DataFrame([
        dict(crop_id='train',split='train',label='LC',labels='LC',status='used'),
        dict(crop_id='val_changed',split='val',label='DC',labels='DC',status='used'),
        dict(crop_id='val_unsure',split='val',label='PB',labels='PB',status='used'),
        dict(crop_id='val_originally_excluded',split='val',label='LC',labels='LC',status='excluded: small'),
        dict(crop_id='val_unchanged',split='val',label='DCA',labels='DCA',status='used'),
    ])
    review=pd.DataFrame([dict(label_id='r1',crop_id='val_changed',label_before='DC',label='PB'),
                         dict(label_id='r2',crop_id='val_unsure',label_before='PB',label='UNSURE')])
    result=revised_frame(base,review).set_index('crop_id')
    assert result.loc['val_changed','label']=='PB'
    assert result.loc['val_unsure','label']=='' and result.loc['val_unsure','labels']=='UNSURE'
    assert result.loc['val_unsure','status'].startswith('excluded: UNSURE')
    for ident in ['train','val_originally_excluded','val_unchanged']:
        pd.testing.assert_series_equal(result.loc[ident],base.set_index('crop_id').loc[ident])
    for ident,before in [('train','LC'),('val_originally_excluded','LC')]:
        bad=pd.DataFrame([dict(label_id='bad',crop_id=ident,label_before=before,label='PB')])
        try:revised_frame(base,bad)
        except AssertionError:pass
        else:raise AssertionError('Accepted a training or previously excluded review row')
    # The eligible scoring population includes new UNSURE rows for accounting but never previously excluded rows.
    eligible_ids=base.loc[(base.split=='val') & (base.status=='used'),'crop_id'].tolist()
    eligible=result.loc[eligible_ids]
    assert len(eligible)==3 and (eligible.status=='used').sum()==2
    assert 'val_originally_excluded' not in eligible.index
    print('Reviewed-only validation application, unchanged train/unreviewed/excluded rows and scoring population: PASS')


if __name__=='__main__':main()
