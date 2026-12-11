import numpy as np
from scipy.ndimage import map_coordinates
from PIL import Image
from pathlib import Path
p=Path('work_moses_4k/guide')
a=np.asarray(Image.open(p/'fixed_eye_sphere.png').convert('RGB'))
H,W=a.shape[:2]
# The 3D camera is at [0,0,1.64], and image center = forward (+Y).
width=3600;height=800;f=width/(2*np.pi);pitch=np.deg2rad(5)
# Start 22.5° to the left of front, clockwise in strict 45° sectors.
yaw=((np.arange(width)+.5)/width)*360-22.5
lat=np.arctan(np.tan(pitch)+(height/2-(np.arange(height)+.5))/f)
u=(yaw/360+.5)*W-.5
v=(.5-lat/np.pi)*H-.5
mx,my=np.meshgrid(u%W,v)
strip=np.stack([map_coordinates(a[:,:,i],[my,mx],order=1,mode='wrap',prefilter=False) for i in range(3)],2).astype(np.uint8)
Image.fromarray(strip).save(p/'cylindrical_360.png')
for n in range(8):
    Image.fromarray(strip[:,n*450:(n+1)*450]).save(p/f'frame_{n+1:02}.png')
# Overlapping 225-degree photographic source guides (five 45-degree sectors each).
# Front: directions 270,315,0,45,90; Rear: 90,135,180,225,270.
front=np.concatenate([strip[:,n*450:(n+1)*450] for n in [6,7,0,1,2]],axis=1)
rear=np.concatenate([strip[:,n*450:(n+1)*450] for n in [2,3,4,5,6]],axis=1)
Image.fromarray(front).save(p/'front_half_guide.png',compress_level=5)
Image.fromarray(rear).save(p/'rear_half_guide.png',compress_level=5)
# 8 directions in 2 rows, solely for internal camera verification.
r=Image.new('RGB',(4*225,2*400))
for n in range(8):r.paste(Image.fromarray(strip[:,n*450:(n+1)*450]).resize((225,400),Image.Resampling.LANCZOS),((n%4)*225,(n//4)*400))
r.save(p/'orientation_review.jpg',quality=89)
print(a.shape,strip.shape,front.shape,rear.shape)
