"""Independent checks of isolated Batch 8/9 membership, provenance and unchanged validation."""
from pathlib import Path
import csv
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]


def rows(rel):
    with (ROOT / rel).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def main():
    s2 = 'data/stage2-crops/'
    old = rows(s2 + 'b18/labels_consensus.csv')
    new = rows(s2 + 'b19/labels_consensus.csv')
    labels = {r['label_id']: r['label'] for r in rows('data/Stage2-Labelling/Batch-9/labels_A.csv')}
    expected = {r['crop_id']: labels[r['label_id']] for r in rows(s2 + 'batch9/batch9_key.csv')}
    assert len(expected) == 732
    metadata = {r['crop_id']: r for r in rows(s2 + 'batch9/crops.csv')}
    batch8_ids = {r['crop_id'] for r in rows(s2 + 'batch8/crops.csv')}
    batch8_labels = rows('data/Stage2-Labelling/Batch-8/labels_A.csv')
    assert len(batch8_ids) == len(batch8_labels) == 1268
    assert not batch8_ids & set(expected)
    assert {r['label'] for r in batch8_labels} == {'PB', 'DC', 'DCA'}
    assert len(list((ROOT / s2 / 'batch8/crops').glob('*.jpg'))) == 1268
    assert len(new) == len(old) + 732
    assert new[:len(old)] == old, 'Existing training and validation rows changed'
    added = new[len(old):]
    assert {r['crop_id']: r['label'] for r in added} == expected
    assert len({r['crop_id'] for r in new}) == len(new)
    roles = {r['new_relpath']: r for r in rows('ops/results/coralnet_photo_roles.csv')}
    val_photos = {r['image'] for r in old if r['split'] == 'val'}
    for r in added:
        assert r['split'] == 'train' and r['batch'] == 'batch9' and r['status'] == 'used'
        assert r['image'] not in val_photos and roles[r['image']]['any_test'].lower() == 'false'
        name = r['crop_id'] + '.jpg'
        assert not (ROOT / s2 / 'batch8/crops' / name).exists(), 'Batch 9 duplicate left in Batch 8'
        assert hashlib.sha256((ROOT / r['crop_dir'] / name).read_bytes()).hexdigest() == metadata[r['crop_id']]['sha256']
    package = rows('data/Stage2-Labelling/Batch-9/labels_A.csv')
    assert len(package) == 732 and all(labels[r['label_id']] == r['label'] for r in package)
    for name in ('12_stage2_training.ipynb', '13_stage2_final_setup.ipynb'):
        nb = json.loads((ROOT / 'ops/work/a18_colab/notebooks/untrained_models' / name).read_text())
        text = '\n'.join(''.join(c['source']) for c in nb['cells'])
        assert 'data/stage2-crops/b19/labels_consensus.csv' in text
        if name.startswith('12'):
            assert 'range(1, 10)' in text, 'Batch 9 unavailable to training'
    print('Disjoint Batch 8/9 membership, crop provenance, train-only roles, unchanged base and notebook wiring: PASS')


if __name__ == '__main__':
    main()
