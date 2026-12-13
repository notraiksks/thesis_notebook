"""A18: preserve Batch 8, copy its unused LC/OTHERS into Batch 9, build b19."""
from pathlib import Path
import hashlib
import json
import shutil

import pandas as pd

V2 = Path(__file__).resolve().parents[2]
S2 = V2 / 'data/stage2-crops'


def main():
    out, batch = S2 / 'b19', S2 / 'batch9'
    package = V2 / 'data/Stage2-Labelling/Batch-9'
    assert not any(p.exists() for p in (out, batch, package)), 'Outputs exist; refusing overwrite'
    base = pd.read_csv(S2 / 'b18/labels_consensus.csv')
    key = pd.read_csv(S2 / 'batch8/batch8_key.csv')
    sheet = pd.read_csv(V2 / 'data/Stage2-Labelling/Batch-8/labels_A.csv').fillna('')
    assert sheet.label_id.is_unique and key.label_id.is_unique
    selected = key[key.kind == 'new'].merge(sheet, on='label_id', validate='one_to_one')
    assert len(selected) == 2000
    selected = selected[selected.label.isin(['LC', 'OTHERS'])].copy()
    assert selected.label.value_counts().to_dict() == {'LC': 413, 'OTHERS': 319}
    crops = pd.read_csv(S2 / 'batch8/crops.csv')
    selected = selected.merge(crops, on='crop_id', validate='one_to_one', suffixes=('', '_crop'))
    assert len(selected) == 732 and not selected.crop_id.isin(base.crop_id).any()
    assert (selected.split == 'train').all()
    assert ((selected.cx2-selected.cx1).combine(selected.cy2-selected.cy1, max) >= 100).all()
    roles = pd.read_csv(V2 / 'ops/results/coralnet_photo_roles.csv').set_index('new_relpath')
    assert selected.image.isin(roles.index).all()
    assert not selected.image.map(roles.any_test).astype(bool).any()
    assert not selected.image.isin(base.loc[base.split == 'val', 'image']).any()
    qs = pd.read_csv(S2 / 'quadrat_splits.csv').set_index('quadrat_key')
    assert (selected.quadrat_key.map(qs.split) == 'train').all()
    additions = pd.DataFrame(dict(crop_id=selected.crop_id, label=selected.label, status='used',
        labels=selected.label, double=False, reference_override=False, image=selected.image,
        site=selected.site, depth=selected.depth, month=selected.month, quadrat_key=selected.quadrat_key,
        split='train', batch='batch9', crop_dir='data/stage2-crops/batch9/crops'))
    result = pd.concat([base, additions[base.columns]], ignore_index=True)
    assert result.crop_id.is_unique
    pd.testing.assert_frame_equal(base[base.split == 'val'].reset_index(drop=True),
                                  result[result.split == 'val'].reset_index(drop=True))
    for row in selected.itertuples():
        src = S2 / 'batch8/crops' / f'{row.crop_id}.jpg'
        assert src.exists()
        assert hashlib.sha256(src.read_bytes()).hexdigest() == row.sha256
    (batch / 'crops').mkdir(parents=True)
    package.mkdir(parents=True)
    out.mkdir()
    for crop_id in selected.crop_id:
        shutil.copy2(S2 / 'batch8/crops' / f'{crop_id}.jpg', batch / 'crops' / f'{crop_id}.jpg')
    crops[crops.crop_id.isin(selected.crop_id)].to_csv(batch / 'crops.csv', index=False)
    selected[['label_id','crop_id','label']].to_csv(batch / 'batch9_key.csv', index=False)
    sheet[sheet.label_id.isin(selected.label_id)].to_csv(package / 'labels_A.csv', index=False)
    (package / 'README.md').write_text('Batch 9: 732 already-labelled Batch 8 patches (413 LC, 319 OTHERS).\n'
        'Original label IDs, labels and crop IDs are preserved. No new annotation needed.\n'
        'Crops: data/stage2-crops/batch9/crops. Original Batch 8 remains unchanged as historical evidence.\n', encoding='utf-8')
    result.to_csv(out / 'labels_consensus.csv', index=False)
    used = result[result.status == 'used']
    summary = dict(amendment='A18', base='b18', added=732, added_by_class={'LC':413,'OTHERS':319},
        rows=len(result), train=int((used.split == 'train').sum()), val=int((used.split == 'val').sum()),
        train_by_class=used[used.split == 'train'].label.value_counts().to_dict(),
        sha256=hashlib.sha256((out / 'labels_consensus.csv').read_bytes()).hexdigest())
    (out / 'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
