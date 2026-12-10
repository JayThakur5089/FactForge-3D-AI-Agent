import bpy
import math
import sys
from pathlib import Path
from mathutils import Vector

# ==========================================
# FACTFORGE 3D - EDUCATIONAL ANIMATION
# ==========================================

# Read command-line arguments
args = sys.argv[sys.argv.index('--') + 1:]

kind = args[0]
out = args[1]

# Create output directory
Path(out, 'frames').mkdir(parents=True, exist_ok=True)

# Clear default objects
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene

# ==========================================
# CPU RENDERING SETTINGS
# ==========================================

scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 16

# Disable denoising completely
scene.cycles.use_denoising = False

for view_layer in scene.view_layers:
    view_layer.cycles.use_denoising = False

# ==========================================
# VIDEO SETTINGS
# ==========================================

scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100

scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 240

scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'

scene.render.filepath = out + '/frames/frame_'

# Background
scene.world.color = (0.008, 0.012, 0.03)

# ==========================================
# MATERIAL FUNCTION
# ==========================================

def mat(name, color, metal=0, rough=0.7):

    material = bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1)
    material.use_nodes = True

    principled = material.node_tree.nodes.get(
        'Principled BSDF'
    )

    principled.inputs['Base Color'].default_value = (
        *color, 1
    )

    principled.inputs['Metallic'].default_value = metal
    principled.inputs['Roughness'].default_value = rough

    return material


# ==========================================
# SPHERE FUNCTION
# ==========================================

def sphere(name, location, radius, material):

    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=48,
        ring_count=24,
        radius=radius,
        location=location
    )

    obj = bpy.context.object
    obj.name = name

    obj.data.materials.append(material)

    return obj


# ==========================================
# MATERIALS
# ==========================================

blue = mat(
    'Ocean blue',
    (0.018, 0.12, 0.65),
    0.2,
    0.45
)

red = mat(
    'Mars rust',
    (0.57, 0.11, 0.04),
    0.05,
    0.9
)

grey = mat(
    'Moon rock',
    (0.47, 0.49, 0.54)
)

gold = mat(
    'Orbit guide',
    (0.08, 0.5, 0.9),
    0.3
)


# ==========================================
# EARTH AND MOON ANIMATION
# ==========================================

if kind == 'orbit':

    earth = sphere(
        'Earth',
        (0, 0, 0),
        1.25,
        blue
    )

    moon = sphere(
        'Moon',
        (2.1, 0, 0),
        0.34,
        grey
    )

    for f in (1, 240):

        moon.location = (
            2.1 * math.cos(
                (f - 1) * 2 * math.pi / 240
            ),
            2.1 * math.sin(
                (f - 1) * 2 * math.pi / 240
            ),
            0
        )

        moon.keyframe_insert(
            data_path='location',
            frame=f
        )

    bpy.ops.mesh.primitive_torus_add(
        major_radius=2.1,
        minor_radius=0.012
    )

    bpy.context.object.data.materials.append(gold)


# ==========================================
# MARS ANIMATION
# ==========================================

elif kind == 'mars':

    mars = sphere(
        'Mars',
        (0, 0, 0),
        1.65,
        red
    )

    for f in (1, 240):

        mars.rotation_euler[2] = (
            (f - 1) * 2 * math.pi / 240
        )

        mars.keyframe_insert(
            data_path='rotation_euler',
            frame=f
        )

    for i in range(45):

        a = i * 2.399

        b = math.acos(
            1 - 2 * (i + 0.5) / 45
        )

        r = 1.65

        p = Vector((
            r * math.sin(b) * math.cos(a),
            r * math.sin(b) * math.sin(a),
            r * math.cos(b)
        ))

        sphere(
            'Surface mineral',
            p,
            0.05 + ((i % 4) * 0.013),
            mat(
                'mineral' + str(i),
                (0.25 + 0.008 * i, 0.06, 0.025)
            )
        )

else:
    raise ValueError(
        f"Unsupported animation type: {kind}"
    )


# ==========================================
# LIGHTING
# ==========================================

light_data = bpy.data.lights.new(
    'Key light',
    'AREA'
)

light_obj = bpy.data.objects.new(
    'Key light',
    light_data
)

scene.collection.objects.link(light_obj)

light_obj.location = (0, -4, 5)

light_data.energy = 1800
light_data.shape = 'DISK'
light_data.size = 6


# ==========================================
# CAMERA
# ==========================================

bpy.ops.object.camera_add(
    location=(0, -8, 4.0)
)

cam = bpy.context.object

direction = Vector((0, 0, 0)) - cam.location

cam.rotation_euler = direction.to_track_quat(
    '-Z',
    'Y'
).to_euler()

cam.data.type = 'ORTHO'
cam.data.ortho_scale = 6.3

scene.camera = cam


# ==========================================
# CAMERA ANIMATION
# ==========================================

for f, dx in [
    (1, -0.25),
    (120, 0.25),
    (240, -0.25)
]:

    cam.location.x = dx

    cam.keyframe_insert(
        data_path='location',
        frame=f
    )


# ==========================================
# FINAL RENDER
# ==========================================

scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'

scene.render.filepath = out + '/frames/frame_'

print("Starting FactForge 3D rendering...")

bpy.ops.render.render(animation=True)

print("FactForge 3D rendering completed.")
