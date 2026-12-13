"""A19: version the current Stage 2 labels using Matthew's explicit review.

Historical files are immutable; training rows are unchanged. No test inputs.
"""
from pathlib import Path
from datetime import datetime
import hashlib
import json

import pandas as pd
from make_gray_dispute_review import validate_review

ROOT=Path(__file__).resolve().parents[2]
S2=ROOT/'data/stage2-crops'
PACKAGE=ROOT/'data/Stage2-Labelling/Review-Model-Disagreements'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def revised_frame(base,review):
    """Apply reviewed validation labels only; keep all rows for coverage accounting."""
    assert base.crop_id.is_unique and review.label_id.is_unique and review.crop_id.is_unique
    keyed=base.set_index('crop_id',drop=False)
    before=keyed.loc[review.crop_id]
    assert (before.split=='val').all() and (before.status=='used').all()
    assert before.label.tolist()==review.label_before.tolist()
    result=base.copy().set_index('crop_id',drop=False)
    for row in review.itertuples():
        result.loc[row.crop_id,'label']='' if row.label=='UNSURE' else row.label
        result.loc[row.crop_id,'labels']=row.label
        result.loc[row.crop_id,'status']='excluded: UNSURE (model-assisted review)' if row.label=='UNSURE' else 'used'
    result=result.reset_index(drop=True)
    pd.testing.assert_frame_equal(base[base.split=='train'].reset_index(drop=True),result[result.split=='train'].reset_index(drop=True))
    untouched=~base.crop_id.isin(review.crop_id)
    pd.testing.assert_frame_equal(base[untouched].reset_index(drop=True),result[untouched].reset_index(drop=True))
    return result


def main():
    pointer=ROOT/'ops/configs/current_stage2_labels.json'
    outputs={name:S2/(name+'_review20261107') for name in ['b17s100','b19']}
    valout=S2/'validation_review20261107'
    assert not pointer.exists() and not any(p.exists() for p in [*outputs.values(),valout]),'Refusing overwrite'
    sheet=pd.read_csv(PACKAGE/'labels_A_model_assisted_review.csv',dtype=str).fillna('')
    original_sheet=pd.read_csv(PACKAGE/'labels_A.csv',dtype=str).fillna('')
    assert validate_review(original_sheet,sheet)==474
    key=pd.read_csv(PACKAGE/'key.csv',dtype=str).fillna('')
    review=key[['label_id','crop_id']].merge(sheet,on='label_id',validate='one_to_one')
    assert len(review)==474 and (review.labeller_name=='Matthew').all()
    assert (review.label!=review.label_before).sum()==184 and (review.label=='UNSURE').sum()==13
    assert not key.image.str.contains('stage2-crops/test').any()
    old_sha={};entries={};frames={}
    for name,target in outputs.items():
        source=S2/name/'labels_consensus.csv';old_sha[name]=sha(source)
        base=pd.read_csv(source,dtype=str).fillna('')
        frame=revised_frame(base,review);frames[name]=frame
        target.mkdir();frame.to_csv(target/'labels_consensus.csv',index=False)
        used=frame[frame.status=='used']
        summary=dict(amendment='A19',method='model-assisted expert revision',source=source.relative_to(ROOT).as_posix(),
            source_sha256=old_sha[name],review_sha256=sha(PACKAGE/'labels_A_model_assisted_review.csv'),
            rows=len(frame),train=int((used.split=='train').sum()),val=int((used.split=='val').sum()),
            previous_val=1258,unsure_excluded=13,confirmed=290,changed_class=171,
            sha256=sha(target/'labels_consensus.csv'))
        (target/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
        entries[name]=dict(path=(target/'labels_consensus.csv').relative_to(ROOT).as_posix(),sha256=summary['sha256'])
        print(name,json.dumps(summary),flush=True)
    cols=['crop_id','label','labels','status','image']
    a=frames['b17s100'];b=frames['b19']
    pd.testing.assert_frame_equal(a[a.split=='val'][cols].reset_index(drop=True),b[b.split=='val'][cols].reset_index(drop=True))
    eligible=pd.read_csv(S2/'b17s100/labels_consensus.csv',dtype=str).fillna('')
    eligible_ids=eligible.loc[(eligible.split=='val') & (eligible.status=='used'),'crop_id'].tolist()
    valout.mkdir();a.set_index('crop_id',drop=False).loc[eligible_ids].to_csv(valout/'labels.csv',index=False)
    review['label_changed']=review.label!=review.label_before
    review.to_csv(valout/'review_ledger.csv',index=False)
    for name in old_sha:assert sha(S2/name/'labels_consensus.csv')==old_sha[name]
    config=dict(amendment='A19',updated=datetime.now().isoformat(timespec='seconds'),method='model-assisted validation revision',
        adopted_base=entries['b17s100'],latest_training_data=entries['b19'],
        validation_key=(valout/'labels.csv').relative_to(ROOT).as_posix(),validation_key_sha256=sha(valout/'labels.csv'),
        historical_sources_preserved=True,training_rows_unchanged=True,scored_validation=1245,total_validation=1258,
        unsure_excluded=13,test_labels_changed=False,note='Current labels for subsequent work; old frozen configs/results remain historical. Future Colab packages must explicitly use these paths.')
    pointer.write_text(json.dumps(config,indent=2),encoding='utf-8')


if __name__=='__main__':main()
