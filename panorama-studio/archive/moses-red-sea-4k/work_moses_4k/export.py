from pathlib import Path
from PIL import Image
import numpy as np,shutil,hashlib,zipfile,json
P=Path('work_moses_4k');D=P/'deliver'
D.mkdir(exist_ok=True)
W,H=2160,3840
base=np.load(P/'base/base_uhd.npy',mmap_mode='r')
assert base.shape==(H,8*W,3)
paths=[]
for i in range(1,9):
    nm=f'{i:02}'
    src=P/'final'/f'{nm}_refined.png' if i in [1,5] else P/'final'/f'{nm}.png'
    assert src.is_file()
    dest=D/f'Moses_Red_Sea_360_4K_{nm}.png'
    shutil.copyfile(src,dest);paths.append(dest)
dest=D/'Moses_Red_Sea_360_4K_09.png'
shutil.copyfile(paths[0],dest);paths.append(dest)
hash_file=lambda f:hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()
sha=[hash_file(f) for f in paths]
assert len(set(sha[:8]))==8 and sha[8]==sha[0]
assert paths[0].read_bytes()==paths[8].read_bytes()
first_cols=[];last_cols=[];boundaries=[]
preview=Image.new('RGB',(9*240,427))
details=Image.new('RGB',(4*320,2*400))
# Focus locations determined from the actual composition.
detail_centers=[(500,1760),(1000,2250),(780,2150),(620,2160),(1430,2050),(1530,2350),(1300,2310),(1100,2250)]
for i,f in enumerate(paths):
    with Image.open(f) as im:im.verify()
    with Image.open(f) as im:
        assert im.size==(W,H) and im.mode=='RGB'
        preview.paste(im.resize((240,427),Image.Resampling.LANCZOS),(i*240,0))
        if i<8:
            a=np.asarray(im)
            s=base[:,i*W:(i+1)*W]
            assert np.array_equal(a[:,:27],s[:,:27]) and np.array_equal(a[:,-27:],s[:,-27:])
            first_cols.append(a[:,0].copy());last_cols.append(a[:,-1].copy())
            boundaries.append((a[:,:384].copy(),a[:,-384:].copy()))
            cx,cy=detail_centers[i]
            crop=im.crop((max(0,cx-240),cy-300,min(W,cx+240),cy+300)).resize((320,400),Image.Resampling.LANCZOS)
            details.paste(crop,((i%4)*320,(i//4)*400))
# All eight wrap joins use the exact common-base pixels; zero overlap in the export.
mae=[]
j=Image.new('RGB',(8*192,960))
for i in range(8):
    z=(i+1)%8
    mae.append(float(np.abs(last_cols[i].astype('int16')-first_cols[z].astype('int16')).mean()))
    bm=float(np.abs(base[:,(i+1)*W-1].astype('int16')-base[:,z*W].astype('int16')).mean())
    assert abs(mae[-1]-bm)<1e-8
    region=np.concatenate([boundaries[i][1],boundaries[z][0]],axis=1)
    j.paste(Image.fromarray(region).resize((192,960),Image.Resampling.LANCZOS),(i*192,0))
preview.save(P/'final/nine_slide_preview.jpg',quality=96,subsampling=0)
j.save(P/'final/all_eight_joins.jpg',quality=96,subsampling=0)
details.save(P/'final/100percent_detail_review.jpg',quality=96,subsampling=0)
# Save a clearly identified preview (not part of the TikTok set).
preview.save(D/'Moses_Red_Sea_360_4K_Preview.jpg',quality=96,subsampling=0)
zfile=D/'Moses_Red_Sea_360_4K_9_Images.zip'
with zipfile.ZipFile(zfile,'w',zipfile.ZIP_STORED,allowZip64=True) as z:
    for i,f in enumerate(paths,1):z.write(f,f'{i:02}.png')
with zipfile.ZipFile(zfile) as z:
    assert z.testzip() is None
    assert z.namelist()==[f'{i:02}.png' for i in range(1,10)]
    for i,n in enumerate(z.namelist()):
        with z.open(n) as f: assert hashlib.file_digest(f,'sha256').hexdigest()==sha[i]
report={'deliverable':'9-slide portrait 4K artistic 360-degree sweep','source_guide_camera_origin_m':[0,0,1.64],'guide_yaw_centres_deg':list(range(0,360,45)),'guide_angular_separation_deg':45,'unique_views':8,'total_slides':9,'dimensions':[W,H],'master_dimensions':[8*W,H],'identical_first_last':True,'zero_export_overlap':True,'edges_locked_to_single_cyclic_master':27,'boundary_mean_abs_rgb_difference':mae,'source_half_native':[2103,748],'direction_detail_native':[941,1672],'extra_native_patches':{'01':[1308,1202],'05':[1532,1027]},'native_quality_note':'UHD pixel dimensions are verified, but detail is AI-reconstructed/resampled, not native whole-frame camera capture; final artwork is constrained to a 360 guide but not a geometrically certified spherical photograph.','zip_integrity':True,'files':[{'file':f.name,'bytes':f.stat().st_size,'sha256':h} for f,h in zip(paths,sha)],'zip_bytes':zfile.stat().st_size,'zip_sha256':hash_file(zfile)}
(P/'final/export_report.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
