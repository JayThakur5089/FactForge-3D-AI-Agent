import bpy, math, random, sys
from pathlib import Path
from mathutils import Vector

args=sys.argv[sys.argv.index('--')+1:]
kind,out=args[:2]
duration=max(15.,float(args[2]) if len(args)>2 else 20.)
end=math.ceil(duration*12)
Path(out,'frames').mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=8;s.cycles.use_denoising=False
for layer in s.view_layers:layer.cycles.use_denoising=False
s.render.resolution_x=540;s.render.resolution_y=960;s.render.resolution_percentage=100;s.render.fps=12;s.frame_start=1;s.frame_end=end
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.filepath=str(Path(out,'frames','frame_'))
s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.001,.001,.004,1);bg.inputs['Strength'].default_value=.15
random.seed(2026)
def mat(name,color,glow=0,metal=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal
 if glow:p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=glow
 return m
def sphere(name,loc,r,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=r,location=loc);o=bpy.context.object;o.name=name;o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
def torus(name,loc,r,thick,m):
 bpy.ops.mesh.primitive_torus_add(major_segments=96,minor_segments=12,location=loc,major_radius=r,minor_radius=thick);o=bpy.context.object;o.name=name;o.data.materials.append(m);return o
def animate(o,prop,frames):
 for f,value in frames:
  if prop=='location':o.location=value
  elif prop=='scale':o.scale=value
  else:o.rotation_euler=value
  o.keyframe_insert(data_path=prop,frame=f)
def line(name,points,thickness,m):
 curve=bpy.data.curves.new(name,'CURVE');curve.dimensions='3D';curve.bevel_depth=thickness;curve.bevel_resolution=2
 poly=curve.splines.new('POLY');poly.points.add(len(points)-1)
 for p,v in zip(poly.points,points):p.co=(*v,1)
 obj=bpy.data.objects.new(name,curve);s.collection.objects.link(obj);obj.data.materials.append(m);return obj
blue=mat('ocean',(.02,.14,.6));green=mat('land',(.13,.35,.14));grey=mat('stone',(.45,.48,.53));orange=mat('hot',(.9,.19,.03),1.5);cyan=mat('science glow',(.05,.5,.9),2);black=mat('black hole',(.001,.001,.003));red=mat('blood',(.65,.02,.04));skin=mat('anatomy',(.55,.18,.17));white=mat('stars',(.8,.85,1),2)
# Background star field
for i in range(100):
 x=random.uniform(-9,9);z=random.uniform(-15,15);y=random.uniform(5,12)
 sphere('star',(x,y,z),random.uniform(.012,.025),white)
if kind in ('orbit','mars','disaster'):
 planet=sphere('planet',(0,0,0),1.55,orange if kind=='mars' else blue)
 # Procedural color breakup on planet, not a real satellite map
 n=planet.data.materials[0].node_tree.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=5
 ramp=planet.data.materials[0].node_tree.nodes.new('ShaderNodeValToRGB')
 ramp.color_ramp.elements[0].color=(.01,.05,.3,1) if kind!='mars' else (.2,.035,.015,1)
 ramp.color_ramp.elements[1].color=(.14,.42,.14,1) if kind!='mars' else (.75,.22,.07,1)
 planet.data.materials[0].node_tree.links.new(n.outputs['Fac'],ramp.inputs['Fac'])
 planet.data.materials[0].node_tree.links.new(ramp.outputs['Color'],planet.data.materials[0].node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
 animate(planet,'rotation_euler',[(1,(0,0,0)),(end,(0,0,2*math.pi))])
 if kind=='orbit':
  moon=sphere('moon',(2.2,0,0),.32,grey)
  for f in range(1,end+1,max(1,end//12)):
   a=2*math.pi*(f-1)/end;moon.location=(2.2*math.cos(a),2.2*math.sin(a),0);moon.keyframe_insert(data_path='location',frame=f)
  torus('orbit',(0,0,0),2.2,.008,cyan)
 if kind=='disaster':
  for i in range(18):
   a=2*math.pi*i/18
   obj=sphere('fragment',(1.7*math.cos(a),1.7*math.sin(a),random.uniform(-.4,.4)),.07,orange)
   v=Vector(obj.location);animate(obj,'location',[(1,tuple(v)),(end,tuple(v*random.uniform(1.6,2.8)))])
elif kind=='black_hole':
 core=sphere('event horizon',(0,0,0),1.25,black)
 # Tilted accretion disk bands, glowing and rotating
 for i in range(9):
  ring=torus('accretion ring',(0,0,0),1.55+i*.12,.025,orange if i%2 else cyan)
  ring.rotation_euler.x=.45
  animate(ring,'rotation_euler',[(1,(.45,0,0)),(end,(.45,0,2*math.pi*(1 if i%2 else -1)))])
 for i in range(24):
  a=2*math.pi*i/24
  obj=sphere('falling particle',(3.5*math.cos(a),3.5*math.sin(a),random.uniform(-.3,.3)),.04,white)
  animate(obj,'location',[(1,tuple(obj.location)),(end,(.9*math.cos(a+2),.9*math.sin(a+2),0))])
elif kind=='human_body':
 # Stylized anatomy, educational conceptual visualization (not clinical accuracy)
 torso=sphere('transparent torso',(0,0,0),1.25,skin);torso.scale=(.7,.45,1.4)
 heart=sphere('heart',(-.25,-.5,.25),.33,red)
 for i in range(4):
  r=.45+i*.18;ring=torus('heartbeat pulse',(-.25,-.5,.25),r,.018,cyan)
  ring.rotation_euler.x=math.pi/2
  animate(ring,'scale',[(1,(.6,.6,.6)),(end//2,(1.15,1.15,1.15)),(end,(.6,.6,.6))])
 for i in range(5):
  x=(i-2)*.23;line('vessel',[(x,-.55,.2),(x*1.5,-.55,-.9)],.025,red)
else:raise ValueError('Unsupported scene: '+kind+'; use orbit, mars, black_hole, human_body, disaster')
# Lights
for name,loc,power,size in [('key',(-4,-5,6),1600,5),('rim',(4,3,1),1100,4)]:
 l=bpy.data.lights.new(name,'AREA');l.energy=power;l.size=size;o=bpy.data.objects.new(name,l);s.collection.objects.link(o);o.location=loc
bpy.ops.object.camera_add(location=(0,-9,2.7));cam=bpy.context.object;s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=6.4
for f,loc,scale in [(1,(0,-10,3),7.2),(end//2,(.5,-8,2.5),5.9),(end,(-.4,-10,3),7.0)]:
 cam.location=loc;cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
 cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_euler',frame=f);cam.data.keyframe_insert(data_path='ortho_scale',frame=f)
print('Rendering',kind,end,'frames')
bpy.ops.render.render(animation=True)
