# Tom Geva's balloon in 3D. blender -b -P balloon.py -- out.png size samples
import bpy,math,sys
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:];OUT,SIZE,SAMP=a[0],int(a[1]),int(a[2]);BG=a[3] if len(a)>3 else "white"
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.render.engine="CYCLES";S.cycles.device="GPU"
p=bpy.context.preferences.addons["cycles"].preferences;p.compute_device_type="OPTIX";p.refresh_devices()
for d in p.devices:d.use=d.type=="OPTIX"
S.cycles.samples=SAMP;S.cycles.use_denoising=True;S.render.resolution_x=S.render.resolution_y=SIZE
S.view_settings.view_transform="Standard";S.view_settings.look="None"
def lin(h):
    v=[int(h[i:i+2],16)/255 for i in(1,3,5)];return[*(c/12.92 if c<=.04045 else((c+.055)/1.055)**2.4 for c in v),1]
def mat(n,c,rough=.4,sheen=0,coat=0,metal=0,weave=0,emit=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=next(x for x in t.nodes if x.type=="BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value=lin(c);b.inputs["Roughness"].default_value=rough;b.inputs["Metallic"].default_value=metal
    b.inputs["Coat Weight"].default_value=coat;b.inputs["Coat Roughness"].default_value=.12;b.inputs["Sheen Weight"].default_value=sheen
    if emit:b.inputs["Emission Color"].default_value=lin(c);b.inputs["Emission Strength"].default_value=emit
    if weave:
        n1=t.nodes.new("ShaderNodeTexNoise");n1.inputs["Scale"].default_value=5;n1.inputs["Detail"].default_value=3
        bp=t.nodes.new("ShaderNodeBump");bp.inputs["Strength"].default_value=weave;bp.inputs["Distance"].default_value=.05
        t.links.new(n1.outputs[0],bp.inputs["Height"]);t.links.new(bp.outputs[0],b.inputs["Normal"])
    return m
NAVY=mat("navy","#0B1738",.46,coat=.08,sheen=.25,weave=.1);BLUE=mat("blue","#1F42FF",.42,coat=.12,sheen=.1,weave=.1)
WHITE=mat("white","#FFFFFF",.45);BOX=mat("box","#14213D",.28,coat=.6);ROPE=mat("rope","#9AA7C2",.5);BL2=mat("line","#3355FF",.3,coat=.5)
# profile of the envelope: radius at height (0 mouth .. 1 crown), smooth like the logo
PTS=[(0,.30),(.06,.40),(.16,.60),(.30,.835),(.45,.965),(.60,1.0),(.74,.935),(.86,.745),(.94,.50),(.985,.24),(1,0)]
def R(u):
    for i in range(len(PTS)-1):
        if u<=PTS[i+1][0]:
            q=[PTS[max(i-1,0)],PTS[i],PTS[i+1],PTS[min(i+2,len(PTS)-1)]];h=q[2][0]-q[1][0];t=(u-q[1][0])/h
            m1=(q[2][1]-q[0][1])/(q[2][0]-q[0][0]) if q[2][0]!=q[0][0] else 0;m2=(q[3][1]-q[1][1])/(q[3][0]-q[1][0]) if i<len(PTS)-2 else -14
            return max(0,(2*t**3-3*t*t+1)*q[1][1]+(t**3-2*t*t+t)*h*m1+(-2*t**3+3*t*t)*q[2][1]+(t**3-t*t)*h*m2)
    return 0
H=2.28;N=16;SEG=36;V=520;PUFF=.075
def U(j):x=j/V;return 1-(1-x)**1.6
def pt(g,s,j):
    u=U(j);r=R(u);th=2*math.pi*(g+s)/N+math.pi/N
    b=math.sin(math.pi*s)**.62*PUFF*r**.8*(4*u*(1-u))**.25 if 0<u<1 else 0
    # small folds where the cloth is gathered at the mouth
    # the stitching pulls the cloth into small creases next to every seam, never two alike
    e=min(s,1-s);k=(g*2+(1 if s>.5 else 0)+(1 if s>.5 and False else 0))%(2*N)
    if 0<u<1:b+=.0075*r**.5*math.exp(-(e/.17)**2)*(1-math.exp(-(e/.03)**2))*(math.sin(u*118+k*1.7+2.2*math.sin(u*19+k))+.6*math.sin(u*67+k*2.9))*min(1,(1-u)*8)
    # the panels are sewn together sideways too
    for q in(.16,.31,.46,.61,.75,.87):b-=.0055*math.exp(-((u-q)/.0045)**2)
    b+=.016*math.sin(s*math.pi*6)*max(0,1-u/.22)*(1 if 0<s<1 else 0)*math.sin(math.pi*s)
    return Vector(((r+b)*math.sin(th),-(r+b)*math.cos(th),u*H+b*(u-.55)*.9))
def mesh(n,vs,fs,m,smooth=True):
    me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(n,me);S.collection.objects.link(o);me.materials.append(m)
    for f in me.polygons:f.use_smooth=smooth
    return o
for g in range(N):
    vs=[pt(g,s/SEG,j) for j in range(V+1) for s in range(SEG+1)];w=SEG+1
    mesh(f"gore{g}",vs,[(j*w+s,j*w+s+1,(j+1)*w+s+1,(j+1)*w+s) for j in range(V) for s in range(SEG)],BLUE if g%2 else NAVY)
def tube(n,pts,r,m,cyc=False):
    c=bpy.data.curves.new(n,"CURVE");c.dimensions="3D";c.bevel_depth=r;c.bevel_resolution=6;sp=c.splines.new("POLY");sp.points.add(len(pts)-1)
    for q,v in zip(sp.points,pts):q.co=(*v,1)
    sp.use_cyclic_u=cyc;c.use_fill_caps=True;o=bpy.data.objects.new(n,c);S.collection.objects.link(o);c.materials.append(m);return o
for g in range(N):tube(f"seam{g}",[pt(g,0,j) for j in range(0,V-8)],.0165,WHITE)
def rbox(n,sz,loc,m,bev,seg=8):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.scale=sz;bpy.ops.object.transform_apply(location=False,scale=True)
    b=o.modifiers.new("b","BEVEL");b.width=bev;b.segments=seg;b.limit_method="NONE";o.data.materials.append(m)
    for f in o.data.polygons:f.use_smooth=True
    return o
# collar
bpy.ops.mesh.primitive_torus_add(major_radius=.315,minor_radius=.052,major_segments=96,minor_segments=24,location=(0,0,-.015));o=bpy.context.object;o.data.materials.append(BOX);o.scale.z=1.25
for f in o.data.polygons:f.use_smooth=True
bpy.ops.mesh.primitive_uv_sphere_add(radius=.085,location=(0,0,H+.0),segments=48,ring_count=24);o=bpy.context.object;o.scale.z=.45;o.data.materials.append(WHITE);bpy.ops.object.shade_smooth()
BZ=-.80;BW,BD,BH=1.22,.72,.66
for sx in(-1,1):
    for y in(-1,1):tube("rope",[(sx*.24,y*.18,-.05),(sx*BW*.41,y*BD*.36,BZ+BH/2-.02)],.0165,ROPE)
rbox("basket",(BW,BD,BH),(0,0,BZ),BOX,.085)
fy=-BD/2-.012
def front(n,pts,r,m):tube(n,[(x,fy,BZ+z) for x,z in pts],r,m)
for i in range(3):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.026,location=(-.43+i*.082,fy,BZ+.205));o=bpy.context.object;o.scale.y=.5;o.data.materials.append(WHITE);bpy.ops.object.shade_smooth()
front("lt",[(-.27,.10),(-.40,-.045),(-.27,-.19)],.025,WHITE);front("gt",[(-.02,.10),(.11,-.045),(-.02,-.19)],.025,WHITE);front("sl",[(-.105,.12),(-.185,-.21)],.025,WHITE)
front("l1",[(.205,.03),(.445,.03)],.024,BL2);front("l2",[(.205,-.115),(.35,-.115)],.024,BL2)

# sky
w=bpy.data.worlds.new("w");S.world=w;w.use_nodes=True;t=w.node_tree;bg=next(n for n in t.nodes if n.type=="BACKGROUND")
ol=next(n for n in t.nodes if n.type=="OUTPUT_WORLD")
def N_(k,**a):
    n=t.nodes.new(k)
    for x,y in a.items():setattr(n,x,y)
    return n
bg.inputs[0].default_value=(.62,.76,1,1);bg.inputs[1].default_value=.62
tc=N_("ShaderNodeTexCoord");sp=N_("ShaderNodeSeparateXYZ");cr=N_("ShaderNodeValToRGB");b2=N_("ShaderNodeBackground");mx=N_("ShaderNodeMixShader");lp=N_("ShaderNodeLightPath")
t.links.new(tc.outputs["Window"],sp.inputs[0]);t.links.new(sp.outputs[1],cr.inputs[0])
SKY={"day":[(0,"#FFFFFF"),(.30,"#E6ECFF"),(1,"#9DB4FF")],"blue":[(0,"#DCE6FF"),(.32,"#8EA8FF"),(1,"#2F52F5")],"white":[(0,"#FFFFFF"),(1,"#EEF2FF")]}[BG]
e=cr.color_ramp.elements
while len(e)<len(SKY):e.new(.5)
for q,(p_,c_) in zip(e,SKY):q.position=p_;q.color=lin(c_)
t.links.new(cr.outputs[0],b2.inputs[0]);t.links.new(lp.outputs["Is Camera Ray"],mx.inputs[0]);t.links.new(bg.outputs[0],mx.inputs[1]);t.links.new(b2.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],ol.inputs[0])
def sun(e,ang,rot,col):
    l=bpy.data.lights.new("s","SUN");l.energy=e;l.angle=math.radians(ang);l.color=col;o=bpy.data.objects.new("s",l);S.collection.objects.link(o)
    o.rotation_euler=(-Vector(rot)).to_track_quat("-Z","Y").to_euler()
sun(4.4,5,(-3.2,-4,4.6),(1,.965,.90));sun(1.3,40,(3,-4,-1.5),(.55,.70,1))
# clouds: real volume, shaped by soft balls and eaten into by noise
CL=[(-1.9,1.1,-1.25,.95),(-1.0,1.5,-1.6,.95),(.2,1.7,-1.75,1.0),(1.35,1.4,-1.5,1.0),(2.2,1.5,-.95,.85),(-2.7,1.6,-.85,.8),(-1.25,-.85,-1.62,.55),(1.25,-.9,-1.66,.55),(0,-.95,-1.85,.6)]
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,.6,-1.5));d=bpy.context.object;d.scale=(8,5,3.2);bpy.ops.object.transform_apply(location=True,scale=True)
m=bpy.data.materials.new("cloud");m.use_nodes=True;t=m.node_tree;t.nodes.clear();o_=N_("ShaderNodeOutputMaterial");vp=N_("ShaderNodeVolumePrincipled");vp.inputs["Color"].default_value=(1,1,1,1);vp.inputs["Anisotropy"].default_value=.0;vp.inputs["Emission Color"].default_value=(.8,.88,1,1);vp.inputs["Emission Strength"].default_value=.010
g_=N_("ShaderNodeNewGeometry");acc=None
def M(op,a,b=None,c=None):
    n=N_("ShaderNodeMath",operation=op)
    for i,v in enumerate((a,b,c)):
        if v is None:continue
        if isinstance(v,(int,float)):n.inputs[i].default_value=v
        else:t.links.new(v,n.inputs[i])
    return n.outputs[0]
for x,y,z,rr in CL:
    v=N_("ShaderNodeVectorMath",operation="DISTANCE");t.links.new(g_.outputs["Position"],v.inputs[0]);v.inputs[1].default_value=(x,y,z)
    f=M("SUBTRACT",1,M("DIVIDE",v.outputs["Value"],rr));acc=f if acc is None else M("SMOOTH_MAX",acc,f,.35)
nz=N_("ShaderNodeTexNoise");nz.inputs["Scale"].default_value=1.9;nz.inputs["Detail"].default_value=9;nz.inputs["Roughness"].default_value=.58;t.links.new(g_.outputs["Position"],nz.inputs["Vector"])
den=M("MULTIPLY",M("SUBTRACT",acc,M("MULTIPLY",M("SUBTRACT",nz.outputs[0],.42),2.3)),70)
t.links.new(M("MINIMUM",M("MAXIMUM",den,0),16),vp.inputs["Density"]);t.links.new(vp.outputs[0],o_.inputs["Volume"]);d.data.materials.append(m)
S.cycles.volume_bounces=32;S.cycles.max_bounces=40
c=bpy.data.cameras.new("c");c.lens=70;co=bpy.data.objects.new("c",c);S.collection.objects.link(co);S.camera=co
aim=Vector((0.02,0,.575));co.location=(1.7,-7.7,-.75);co.rotation_euler=(aim-co.location).to_track_quat("-Z","Y").to_euler();co.rotation_euler.rotate_axis("Z",math.radians(-4))
S.render.filepath=OUT;bpy.ops.render.render(write_still=True)
