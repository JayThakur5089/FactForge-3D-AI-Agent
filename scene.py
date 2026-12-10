import bpy, math, sys, random
from pathlib import Path
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
kind, out = args[:2]
duration = max(15.0, float(args[2]) if len(args)>2 else 15.0)
root=Path(out); (root/'frames').mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=8
scene.render.threads_mode='FIXED';scene.render.threads=2
for layer in scene.view_layers: layer.cycles.use_denoising=False
scene.cycles.use_denoising=False
scene.render.resolution_x=540;scene.render.resolution_y=960;scene.render.resolution_percentage=100
scene.render.fps=12;scene.frame_start=1;scene.frame_end=math.ceil(duration*12)
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
scene.render.filepath=str(root/'frames'/'frame_')
scene.world.color=(0,0,0)
scene.view_settings.view_transform='Standard'
scene.view_settings.look='Medium High Contrast'
scene.view_settings.exposure=0
scene.view_settings.gamma=1

def material(name,color,metal=0,rough=.7,emission=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 if emission:
  p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=emission
 return m

def globe(name,loc,r,mat):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=r,location=loc)
 o=bpy.context.object;o.name=name;o.data.materials.append(mat)
 bpy.ops.object.shade_smooth();return o

def procedural_planet(name,loc,r,mars=False):
 m=material(name+' surface',(.1,.2,.5))
 nt=m.node_tree;nodes=nt.nodes;links=nt.links;p=nodes.get('Principled BSDF')
 noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=4.5 if not mars else 6
 noise.inputs['Detail'].default_value=5;noise.inputs['Roughness'].default_value=.67
 ramp=nodes.new('ShaderNodeValToRGB')
 if mars:
  ramp.color_ramp.elements[0].position=.2;ramp.color_ramp.elements[0].color=(.13,.025,.012,1)
  ramp.color_ramp.elements[1].position=.8;ramp.color_ramp.elements[1].color=(.85,.27,.09,1)
 else:
  ramp.color_ramp.elements[0].position=.43;ramp.color_ramp.elements[0].color=(.008,.045,.24,1)
  ramp.color_ramp.elements[1].position=.55;ramp.color_ramp.elements[1].color=(.10,.31,.12,1)
  e=ramp.color_ramp.elements.new(.69);e.color=(.35,.29,.14,1)
  e=ramp.color_ramp.elements.new(.83);e.color=(.84,.85,.81,1)
 links.new(noise.outputs['Fac'],ramp.inputs['Fac']);links.new(ramp.outputs['Color'],p.inputs['Base Color'])
 bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.12;bump.inputs['Distance'].default_value=.06
 links.new(noise.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs['Normal'],p.inputs['Normal'])
 return globe(name,loc,r,m)

blue=material('Atmosphere blue',(.05,.30,.9),emission=.15)
moonmat=material('Moon grey',(.44,.46,.48))
if kind=='mars':
 planet=procedural_planet('Mars',(0,0,0),1.4,True)
else:
 planet=procedural_planet('Earth',(0,0,0),1.4)
 moon=globe('Moon',(2.25,0,0),.34,moonmat)
 # Moon circles Earth once during video, with visible changing depth.
 for frame in (1,scene.frame_end//4,scene.frame_end//2,3*scene.frame_end//4,scene.frame_end):
  angle=2*math.pi*(frame-1)/max(1,scene.frame_end-1)
  moon.location=(2.25*math.cos(angle),2.25*math.sin(angle),.13*math.sin(angle))
  moon.keyframe_insert(data_path='location',frame=frame)
 # Deliberately faint orbit guide rather than bright cartoon ring.
 bpy.ops.mesh.primitive_torus_add(major_radius=2.25,minor_radius=.008,major_segments=160,minor_segments=8)
 bpy.context.object.data.materials.append(material('Orbit path',(.025,.075,.16),emission=.1))

# Atmosphere rim as slightly larger transparent shell; only for Earth.
if kind!='mars':
 atmosphere=globe('Thin atmosphere',(0,0,0),1.435,blue)
 p=blue.node_tree.nodes.get('Principled BSDF');p.inputs['Alpha'].default_value=.08

# Stars: deterministic scattered points at varied depths.
random.seed(2026)
star_mats=[material('Star '+str(i),(c,c*.95,c*.82),emission=3) for i,c in enumerate([.6,.85,1.0])]
for i in range(180):
 x=random.uniform(-12,12);z=random.uniform(-18,18);y=random.uniform(5,13)
 bpy.ops.mesh.primitive_uv_sphere_add(segments=6,ring_count=4,radius=random.uniform(.012,.035),location=(x,y,z))
 bpy.context.object.data.materials.append(star_mats[i%3])

sun=bpy.data.lights.new('Sunlight','AREA');sun.energy=1700;sun.shape='DISK';sun.size=5
obj=bpy.data.objects.new('Sunlight',sun);scene.collection.objects.link(obj);obj.location=(-4,-5,6)
fill=bpy.data.lights.new('Cool fill','AREA');fill.energy=260;fill.size=6
obj=bpy.data.objects.new('Cool fill',fill);scene.collection.objects.link(obj);obj.location=(5,2,-1)

bpy.ops.object.camera_add(location=(0,-9,2.4));cam=bpy.context.object;scene.camera=cam
cam.data.type='PERSP';cam.data.lens=42
# 3 camera compositions: establishing, close-up, orbital pull-back.
shots=[(1,(0,-10,3.0),45),(max(2,scene.frame_end//3),(1.0,-7.0,2.0),50),
       (max(3,2*scene.frame_end//3),(-.7,-8.0,1.5),39),(scene.frame_end,(0,-10,3.0),45)]
for f,loc,lens in shots:
 cam.location=loc;cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=lens
 cam.keyframe_insert(data_path='location',frame=f)
 cam.keyframe_insert(data_path='rotation_euler',frame=f)
 cam.data.keyframe_insert(data_path='lens',frame=f)
for f in (1,scene.frame_end):
 planet.rotation_euler.z=2*math.pi*(f-1)/max(1,scene.frame_end-1)
 planet.keyframe_insert(data_path='rotation_euler',frame=f)
scene.render.film_transparent=False
print('Rendering',scene.frame_end,'frames for',duration,'seconds')
bpy.ops.render.render(animation=True)
