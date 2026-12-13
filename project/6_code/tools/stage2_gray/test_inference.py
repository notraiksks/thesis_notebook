"""Fixed, unlabeled inference only. No labels, training, threshold fitting or scoring."""
from pathlib import Path
from datetime import datetime
import argparse,gc,hashlib,json,os,time,zipfile
import numpy as np
import pandas as pd
from PIL import Image

ROOT=Path(__file__).resolve().parent
def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1<<22),b''):h.update(b)
    return h.hexdigest()
def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True);temp=path.with_name(path.name+'.partial')
    temp.write_text(json.dumps(value,indent=2,allow_nan=False),encoding='utf-8');temp.replace(path)
def complete(folder,identity):
    p=folder/'COMPLETE.json'
    if not p.exists():return False
    record=json.loads(p.read_text());assert record['identity']==identity,'Output identity mismatch'
    for name,digest in record['files'].items():assert sha(folder/name)==digest,f'Corrupt output: {name}'
    return True
def mask_images(frame,config,out,identity):
    import torch
    from bggray_core import effective_mask
    directory=ROOT/'masks';directory.mkdir(exist_ok=True);saved=out/'masks'
    if complete(saved,identity):
        with zipfile.ZipFile(saved/'masks.zip') as z:
            assert set(z.namelist())=={c+'.png' for c in frame.crop_id}
            for name in z.namelist():assert Path(name).name==name; (directory/name).write_bytes(z.read(name))
        records=pd.read_csv(saved/'masks.csv')
        assert set(records.crop_id)==set(frame.crop_id) and records.crop_id.is_unique
        for row in records.itertuples():assert sha(directory/(row.crop_id+'.png'))==row.sha256
        return
    from ultralytics import SAM
    weights=ROOT/'sam2.1_b.pt';sam=SAM(str(weights));assert sha(weights)==config['inference']['sam_sha256']
    rows=[]
    for number,row in enumerate(frame.itertuples(),1):
        with Image.open(ROOT/'crops'/(row.crop_id+'.jpg')) as im:image=im.convert('RGB')
        assert image.size==(row.cw,row.ch)
        box=[getattr(row,c) for c in ['bx1','by1','bx2','by2']]
        prediction=sam.predict(np.ascontiguousarray(np.asarray(image)[...,::-1]),bboxes=[box],device='0',verbose=False)[0]
        raw=np.zeros((image.height,image.width),bool) if prediction.masks is None or not len(prediction.masks.data) else prediction.masks.data[0].cpu().numpy()>.5
        assert raw.shape==(image.height,image.width)
        mask,fraction,fallback=effective_mask(raw,box);path=directory/(row.crop_id+'.png');Image.fromarray(mask.astype(np.uint8)*255).save(path)
        rows.append(dict(crop_id=row.crop_id,sha256=sha(path),mask_frac_box=fraction,fallback=fallback))
        if number%100==0:print('Masks',number,'/',len(frame),flush=True)
    del prediction,sam;gc.collect();torch.cuda.empty_cache()
    saved.mkdir(parents=True,exist_ok=True);pd.DataFrame(rows).to_csv(saved/'masks.csv',index=False)
    with zipfile.ZipFile(saved/'masks.zip.partial','w',zipfile.ZIP_DEFLATED) as z:
        for cid in frame.crop_id:z.write(directory/(cid+'.png'),cid+'.png')
    (saved/'masks.zip.partial').replace(saved/'masks.zip')
    save(saved/'COMPLETE.json',dict(identity=identity,files={n:sha(saved/n) for n in ['masks.csv','masks.zip']}))
def tensors(frame):
    import torch
    import train_stage2 as ts
    from bggray_core import composite
    cache={m:torch.empty((len(frame),3,224,224),dtype=torch.float32) for m in ['RGB','background_gray']}
    tf=ts.transforms(False,224)
    for i,row in enumerate(frame.itertuples()):
        with Image.open(ROOT/'crops'/(row.crop_id+'.jpg')) as im:image=im.convert('RGB')
        with Image.open(ROOT/'masks'/(row.crop_id+'.png')) as im:mask=np.asarray(im.convert('L'))>127
        cache['RGB'][i]=tf(image);cache['background_gray'][i]=tf(composite(image,mask))
    return cache
def predict(model,cache,device='cuda',batch=64):
    import torch
    result=[];model.eval()
    with torch.inference_mode():
        for i in range(0,len(cache),batch):
            x=cache[i:i+batch].to(device);flip=x.flip(3)
            views=[torch.rot90(x,k,[2,3]) for k in range(4)]+[torch.rot90(flip,k,[2,3]) for k in range(4)]
            result.append(np.stack([model(v).softmax(1).cpu().numpy() for v in views],1))
    return np.concatenate(result)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);args=ap.parse_args()
    import torch,torchvision,PIL,ultralytics
    torch.set_num_threads(1);torch.backends.cudnn.deterministic=True;torch.backends.cudnn.benchmark=False
    os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8');torch.use_deterministic_algorithms(True,warn_only=True)
    assert torch.cuda.is_available() and 'L4' in torch.cuda.get_device_name(0),'L4 required'
    config=json.loads((ROOT/'comparison_config.json').read_text());approval=json.loads((ROOT/'APPROVAL.json').read_text())
    config_sha=sha(ROOT/'comparison_config.json');assert config_sha==approval['config_sha256'] and approval['phrase']=='APPROVE V2 TEST '+config_sha[:10]
    assert str(torch.__version__)==config['inference']['torch'] and str(torchvision.__version__)==config['inference']['torchvision']
    runtime=dict(torch=str(torch.__version__),torchvision=str(torchvision.__version__),pillow=PIL.__version__,numpy=np.__version__,ultralytics=ultralytics.__version__,gpu=torch.cuda.get_device_name(0))
    manifest=json.loads((ROOT/'MANIFEST.json').read_text());identity=hashlib.sha256((manifest['zip_sha256']+json.dumps(runtime,sort_keys=True)).encode()).hexdigest()
    out=args.out;out.mkdir(parents=True,exist_ok=True)
    if (out/'IDENTITY.json').exists():assert json.loads((out/'IDENTITY.json').read_text())['identity']==identity
    save(out/'IDENTITY.json',dict(identity=identity,config_sha256=config_sha,bundle_sha256=manifest['zip_sha256']));save(out/'runtime.json',runtime)
    frame=pd.read_csv(ROOT/'inputs.csv');assert list(frame.columns)==['crop_id','cw','ch','bx1','by1','bx2','by2','source_sha256']
    assert len(frame)==config['input']['expected_eligible'] and frame.crop_id.is_unique and (frame[['cw','ch']].max(axis=1)>=100).all()
    for row in frame.itertuples():assert sha(ROOT/'crops'/(row.crop_id+'.jpg'))==row.source_sha256
    started=time.time();save(out/'RUN_STARTED.json',dict(utc=datetime.now().isoformat(),identity=identity))
    pending=[key for key in config['models'] if not complete(out/'models'/key,identity)]
    if pending:
        mask_images(frame,config,out,identity);cache=tensors(frame)
        from torchvision.models import resnet50
        for key in pending:
            item=config['models'][key];path=ROOT/'models'/(key+'.pt');assert sha(path)==item['sha256']
            k=2 if item['task']=='filter' else 4
            model=resnet50();model.fc=torch.nn.Linear(model.fc.in_features,k)
            model.load_state_dict(torch.load(path,map_location='cpu',weights_only=True));model=model.cuda().eval()
            mode='background_gray' if key.startswith('gray_') else 'RGB'
            probability=predict(model,cache[mode]);assert probability.shape==(len(frame),8,k) and np.isfinite(probability).all()
            np.testing.assert_allclose(probability.sum(2),1,atol=1e-5)
            directory=out/'models'/key;directory.mkdir(parents=True,exist_ok=True)
            np.savez_compressed(directory/'predictions.partial.npz',crop_ids=frame.crop_id.to_numpy(dtype=str),probabilities=probability)
            (directory/'predictions.partial.npz').replace(directory/'predictions.npz')
            save(directory/'COMPLETE.json',dict(identity=identity,model=key,weights_sha256=item['sha256'],files={'predictions.npz':sha(directory/'predictions.npz')}))
            done=sum(complete(out/'models'/name,identity) for name in config['models'])
            save(out/'progress.json',dict(completed=done,total=15,last_model=key));print('Saved',key,done,'/15',flush=True)
            del model;gc.collect();torch.cuda.empty_cache()
    assert all(complete(out/'models'/key,identity) for key in config['models'])
    save(out/'FINAL_COMPLETE.json',dict(identity=identity,config_sha256=config_sha,completed_models=15,n_crops=len(frame),seconds=time.time()-started,scored=False))
    save(out/'progress.json',dict(completed=15,total=15,finished=True));print('All predictions saved. Labels remain local; scoring pending.',flush=True)
if __name__=='__main__':main()
