# Rebuild only in a working copy; these settings match the successful Dec 11 CPU render.
import bpy, math, random, os
from mathutils import Vector
from math import sin,cos,pi,sqrt,exp
random.seed(14)
OUT=os.path.abspath('work_moses_4k/guide')
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=8
scene.cycles.use_denoising=False
scene.cycles.max_bounces=2;scene.cycles.diffuse_bounces=1;scene.cycles.glossy_bounces=1
scene.render.resolution_x=3072;scene.render.resolution_y=1536;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.render.image_settings.compression=25
scene.render.threads_mode='FIXED';scene.render.threads=8
scene.view_settings.view_transform='AgX'
def mat(name,color,rough=.7,metal=0.):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    return m
def noise_mat(name,c1,c2,scale=4.,rough=.75,bump=.1):
    m=mat(name,c1,rough); nt=m.node_tree;p=nt.nodes.get('Principled BSDF')
    tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=4;tex.inputs['Roughness'].default_value=.7
    ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.16;ramp.color_ramp.elements[0].color=(*c1,1);ramp.color_ramp.elements[1].position=.84;ramp.color_ramp.elements[1].color=(*c2,1)
    nt.links.new(tex.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],p.inputs['Base Color'])
    b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.5;b.inputs['Distance'].default_value=bump;nt.links.new(tex.outputs['Fac'],b.inputs['Height']);nt.links.new(b.outputs['Normal'],p.inputs['Normal'])
    return m
ground=noise_mat('Dry sandy seabed',(.29,.18,.095),(.73,.53,.31),22,.88,.08)
mountain=noise_mat('Ancient arid hills',(.18,.13,.09),(.52,.36,.20),15,.93,.24)
rockm=[mat('Stone '+str(i),c,.9) for i,c in enumerate([(.26,.22,.17),(.45,.37,.25),(.18,.16,.13),(.56,.47,.35)])]
water=noise_mat('Deep moving turquoise water',(.003,.09,.135),(.035,.40,.43),12,.32,.42)
foam=mat('Sea foam',(.72,.88,.86),.6)
robe=[mat('Linen '+str(i),c,.92) for i,c in enumerate([(.53,.38,.23),(.72,.60,.43),(.45,.22,.125),(.30,.36,.33),(.63,.45,.28),(.35,.17,.13),(.41,.35,.25),(.81,.72,.56)])]
skin=[mat('Skin '+str(i),c,.6) for i,c in enumerate([(.57,.30,.15),(.40,.22,.115),(.68,.40,.23),(.48,.27,.14)])]
hair=[mat('Hair dark',(.045,.028,.018)),mat('Hair gray',(.30,.28,.24)),mat('Hair brown',(.13,.075,.04))]
wood=mat('Worn wooden staff',(.27,.12,.045),.84)
black=mat('Eyes',(.03,.02,.016),.75)
sandals=mat('Leather sandals',(.13,.065,.035),.89)
def mesh_obj(name,verts,faces,m,smooth=True):
    me=bpy.data.meshes.new(name+' mesh');me.from_pydata(verts,[],faces);me.update()
    ob=bpy.data.objects.new(name,me);scene.collection.objects.link(ob);me.materials.append(m)
    if smooth:
        for p in me.polygons:p.use_smooth=True
    return ob
def instance(name,template,loc,scale,m,rot=None):
    ob=bpy.data.objects.new(name,template);scene.collection.objects.link(ob);ob.location=loc;ob.scale=scale
    if len(template.materials)==0:template.materials.append(m)
    ob.material_slots[0].link='OBJECT';ob.material_slots[0].material=m
    if rot is not None:ob.rotation_mode='QUATERNION';ob.rotation_quaternion=rot
    return ob
# sphere and cylinder mesh templates
bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8);tmp=bpy.context.object;sphere=tmp.data.copy()
for p in sphere.polygons:p.use_smooth=True
bpy.data.objects.remove(tmp,do_unlink=True)
bpy.ops.mesh.primitive_cylinder_add(vertices=10,radius=1,depth=1);tmp=bpy.context.object;cyl=tmp.data.copy()
for p in cyl.polygons:p.use_smooth=True
bpy.data.objects.remove(tmp,do_unlink=True)
def ell(n,l,s,m):return instance(n,sphere,l,s,m)
def seg(n,a,b,r,m):
    a,b=Vector(a),Vector(b);d=b-a;rot=d.to_track_quat('Z','Y')
    return instance(n,cyl,(a+b)/2,(r,r,d.length),m,rot)
# slight natural roughness of dry terrain
verts=[];faces=[];N=82
for j in range(N+1):
    y=-100+j*440/N
    for i in range(N+1):
        x=-210+i*420/N
        z=.11*sin(x*.31)*cos(y*.27)+.035*sin(x*.9+y*.47)
        verts.append((x,y,z-.03))
for j in range(N):
    for i in range(N):
        a=j*(N+1)+i;faces.append((a,a+1,a+N+2,a+N+1))
mesh_obj('Seabed corridor',verts,faces,ground)
# mountain range only behind the origin; front stays open.
verts=[];faces=[];nx=72;ny=46
for j in range(ny+1):
    y=-250+j*205/ny
    for i in range(nx+1):
        x=-180+i*360/nx
        ridge=(14+13*sin(x*.052+1.2)**2+9*cos(x*.095-1.3)**2)
        z=ridge*exp(-((y+125)/55)**2)+(5+4*sin(x*.15+y*.08)**2)*exp(-((y+80)/32)**2)
        z+=2.2*sin(x*.27)*cos(y*.18)*exp(-((y+125)/58)**2)
        verts.append((x,y,z-.05))
for j in range(ny):
    for i in range(nx):
        a=j*(nx+1)+i; faces.append((a,a+1,a+nx+2,a+nx+1))
mesh_obj('Rear desert hills',verts,faces,mountain)
# Irregular flowing sea walls, geometric continuity in all yaw directions.
def wall_coords(sign,y,t):
    start=max(0,min(1,(y+26)/22));start=start*start*(3-2*start)
    h=(16.0+1.65*sin(y*.17)+1.0*sin(y*.43)+.44*cos(y*.91))*max(.01,start)
    base=14.7+1.2*sin(y*.15+sign*.7)+.6*sin(y*.45)+.3*cos(y*.81)
    x=sign*(base+.85*sin(y*.55+t*9)*sin(pi*t)+.45*cos(y*.89-t*15)*sin(pi*t)+2.2*t-3.0*t**4)
    return (x,y,max(0,t*h))
for sign in [-1,1]:
    verts=[];faces=[];ny=233;nz=43
    for j in range(ny+1):
        y=-26+j*312/ny
        for k in range(nz+1):
            t=k/nz;verts.append(wall_coords(sign,y,t))
    for j in range(ny):
        for k in range(nz):
            a=j*(nz+1)+k;faces.append((a,a+1,a+nz+2,a+nz+1) if sign<0 else (a,a+nz+1,a+nz+2,a+1))
    mesh_obj(('Left' if sign<0 else 'Right')+' continuous sea wall',verts,faces,water)
    # top lip and floor water indication, curved white foam with noisy offsets.
    def curve(name,points,r,material):
        cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=1;cu.bevel_depth=r;cu.bevel_resolution=0
        sp=cu.splines.new('POLY');sp.points.add(len(points)-1)
        for q,p in zip(sp.points,points):q.co=(*p,1)
        ob=bpy.data.objects.new(name,cu);scene.collection.objects.link(ob);cu.materials.append(material);return ob
    pts=[wall_coords(sign,-25+j*2,1) for j in range(150)]
    curve('Continuous crest',pts,.25,foam)
    pts=[(wall_coords(sign,-25+j*1.65,0)[0]-sign*.7,-25+j*1.65,.065) for j in range(180)]
    curve('Foam at base',pts,.33,foam)
    for i in range(108):
        yy=random.uniform(-15,185);hh=random.uniform(.25,1);jj=random.uniform(.6,2.2)
        pts=[]
        for k in range(12):
            t=hh*(k/11);y=yy+jj*sin(t*5+yy*.25)+.2*sin(t*20)
            x,y,z=wall_coords(sign,y,t);pts.append((x-sign*.03,y,z+.02))
        curve('Water foam flow',pts,random.uniform(.025,.08),foam)
# nearby stones, selective so geometry is readable
for i in range(220):
    x=random.uniform(-13.8,13.8);y=random.uniform(-39,55)
    if abs(x)<.9 and abs(y)<4:continue
    z=random.uniform(.06,.21);s=random.uniform(.07,.46)
    if random.random()<.07:s*=2.4
    ell('Exposed stone',(x,y,z*.6),(s,s*random.uniform(.65,1.3),z),random.choice(rockm))
# cloth mesh, simple silhouette from exact 3D geometry: serves as composition reference only.
rings=[(.22,.28,.17),(.40,.28,.18),(.74,.24,.16),(1.05,.22,.15),(1.29,.26,.17),(1.43,.17,.12)]
verts=[];faces=[];n=16
for z,rx,ry in rings:
    for k in range(n):
        a=2*pi*k/n;verts.append((rx*cos(a),ry*sin(a),z))
for j in range(len(rings)-1):
    for k in range(n):
        a=j*n+k;b=j*n+(k+1)%n;faces.append((a,b,b+n,a+n))
faces.append(tuple(range(n-1,-1,-1)));faces.append(tuple(range((len(rings)-1)*n,len(rings)*n)))
me=bpy.data.meshes.new('Robe base');me.from_pydata(verts,[],faces);me.update()
for p in me.polygons:p.use_smooth=True
def human(name,x,y,height=1.73,color=0,angle=0,style='adult',detail=True):
    s=height/1.73;ang=math.radians(angle);a=cos(ang);b=sin(ang)
    def P(v):
        xx,yy,zz=v;return (x+s*(xx*a-yy*b),y+s*(xx*b+yy*a),s*zz)
    q=Vector((0,0,1)).rotation_difference(Vector((0,0,1)))
    from mathutils import Quaternion
    q=Quaternion((0,0,1),ang)
    cl=robe[color%len(robe)];sk=random.choice(skin);ha=hair[1 if style=='moses' else random.choice([0,2])]
    instance(name+' robe',me,(x,y,0),(s,s,s),cl,q)
    # feet in stable walking positions
    ell(name+' left sandal',P((-.12,.055,.063)),(.10*s,.19*s,.064*s),sandals)
    ell(name+' right sandal',P((.12,-.08,.063)),(.10*s,.18*s,.064*s),sandals)
    if detail:
        seg(name+' lower leg',P((-.11,.015,.12)),P((-.115,0,.40)),.075*s,sk)
        seg(name+' lower leg',P((.115,-.045,.12)),P((.115,-.04,.40)),.072*s,sk)
    ell(name+' head',P((0,0,1.575)),(.115*s,.105*s,.15*s),sk)
    ell(name+' hair',P((0,-.023,1.645)),(.121*s,.107*s,.092*s),ha)
    # front direction local +Y; the nose/body orientation must be clear in rear view.
    if detail:
        ell(name+' nose',P((0,.103,1.568)),(.032*s,.046*s,.036*s),sk)
        for sx in [-1,1]:
            ell(name+' eye',P((sx*.042,.091,1.61)),(.017*s,.011*s,.014*s),black)
        if style in ['man','moses','adult']:
            ell(name+' beard',P((0,.078,1.495)),(.082*s,.062*s,.075*s),ha)
        if style in ['woman','child','wrap']:
            ell(name+' headcloth',P((0,-.015,1.665)),(.125*s,.12*s,.067*s),cl)
            ell(name+' shawl',P((0,-.035,1.39)),(.15*s,.10*s,.19*s),cl)
        for sign in [-1,1]:
            shoulder=(sign*.237,0,1.34)
            if style=='moses' and sign==1:
                elbow=(.48,.23,1.50);hand=(.53,.48,1.84)
            elif style=='woman':
                elbow=(sign*.32,.08,1.08);hand=(sign*.21,.28,1.15)
            else:
                elbow=(sign*.29,.06,.99);hand=(sign*.29,.18,.82)
            seg(name+' sleeve',P(shoulder),P(elbow),.085*s,cl)
            seg(name+' forearm',P(elbow),P(hand),.053*s,sk)
            ell(name+' hand',P(hand),(.057*s,.05*s,.068*s),sk)
        if style=='moses':
            # distinctive rust cloak on his back and single raised shepherd's staff.
            ell(name+' rust cloak',P((0,-.125,.99)),(.282*s,.115*s,.55*s),robe[5])
            seg(name+' single raised staff',P((.53,.48,.28)),P((.53,.48,2.27)),.035*s,wood)
        elif style=='woman':
            ell(name+' bundle',P((0,.245,1.07)),(.28*s,.17*s,.22*s),robe[1])
        elif style=='man':
            ell(name+' pack',P((0,-.22,1.16)),(.25*s,.18*s,.27*s),robe[2])
# Key nearby figures: one physical arrangement, all crossing in +Y.
human('Moses',-.67,3.65,1.81,7,-24,'moses')
human('Forward right traveler',2.40,3.7,1.75,3,-8,'man')
human('Forward left traveler',-2.65,3.45,1.62,5,0,'woman')
# Leave the center of side wall directions open for visual joins.
human('Right-side observer',3.9,1.55,1.72,2,-52,'man')
human('Left-side observer',-3.5,1.30,1.65,1,60,'woman')
human('Approaching right traveler',2.95,-3.4,1.78,4,3,'man')
human('Approaching right child',2.1,-3.7,1.22,1,3,'child')
human('Rear mother',-.28,-4.35,1.65,5,2,'woman')
human('Rear son',.65,-4.9,1.22,7,0,'child')
human('Rear old traveler',1.6,-6.0,1.72,0,-2,'man')
human('Approaching left traveler',-3.3,-3.8,1.74,6,0,'man')
human('Approaching left woman',-2.4,-4.4,1.62,4,5,'woman')
# Secondary figures placed in the same physical corridor.
for i in range(110):
    y=random.uniform(7,105); x=random.uniform(-10.8,10.8)
    human('Forward multitude',x,y,random.uniform(1.42,1.85),random.randrange(8),random.uniform(-17,17),'wrap',y<17)
for i in range(140):
    y=random.uniform(-84,-7.5);w=11+max(0,(-y-15)*.16);x=random.uniform(-w,w)
    human('Arriving multitude',x,y,random.uniform(1.42,1.86),random.randrange(8),random.uniform(-14,14),'adult',y>-15)
# Atmospheric lighting. Low golden sun from the front, shadows consistent in all views.
world=bpy.data.worlds.new('Dawn sky');world.use_nodes=True
nt=world.node_tree;bg=nt.nodes.get('Background');bg.inputs['Strength'].default_value=.27
sky=nt.nodes.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_elevation=math.radians(8);sky.sun_rotation=math.radians(90);sky.altitude=.2;sky.air_density=1.15;sky.dust_density=2.05;sky.sun_disc=True
nt.links.new(sky.outputs[0],bg.inputs['Color']);scene.world=world
sun_data=bpy.data.lights.new('East dawn','SUN');sun_data.energy=2.2;sun_data.color=(1.0,.82,.61);sun_data.angle=math.radians(8)
sun=bpy.data.objects.new('Sun located toward crossing',sun_data);scene.collection.objects.link(sun);sun.rotation_euler=Vector((0,-1,-.18)).to_track_quat('-Z','Y').to_euler()
# Exact fixed camera -- horizontal center aims along +Y.
camdata=bpy.data.cameras.new('Single panoramic observer')
camdata.type='PANO';camdata.panorama_type='EQUIRECTANGULAR';camdata.longitude_min=-pi;camdata.longitude_max=pi;camdata.latitude_min=-pi/2;camdata.latitude_max=pi/2
cam=bpy.data.objects.new('Fixed human-eye camera',camdata);scene.collection.objects.link(cam);cam.location=(0,0,1.64);cam.rotation_euler=(pi/2,0,0);scene.camera=cam
scene.render.filepath=os.path.join(OUT,'fixed_eye_sphere.png')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'spatial_layout.blend'))
bpy.ops.render.render(write_still=True)
