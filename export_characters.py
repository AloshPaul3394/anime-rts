import bpy, os

OUTPUT_DIR = os.path.join(os.path.dirname(bpy.data.filepath), "public/assets/characters")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Rest pose
for obj in bpy.data.objects:
    if obj.type == 'ARMATURE':
        obj.data.pose_position = 'REST'

# Make ALL objects visible in view layer so they can be selected
for obj in bpy.data.objects:
    obj.hide_set(False)
    obj.hide_viewport = False

bpy.context.view_layer.update()

# Deselect all
for obj in bpy.data.objects:
    obj.select_set(False)

# Select meshes from our collections
for coll in bpy.data.collections:
    if any(x in coll.name.lower() for x in ['skin','clothes','import']):
        for obj in coll.all_objects:
            if obj.type == 'MESH':
                try:
                    obj.select_set(True)
                    print(f"  Selected: {obj.name}")
                except Exception as e:
                    print(f"  Skipped {obj.name}: {e}")

out = os.path.join(OUTPUT_DIR, "ana_oc_full.glb")
bpy.ops.export_scene.gltf(
    filepath=out,
    use_selection=True,
    export_format='GLB',
    export_apply=True,
    export_animations=False,
    export_rest_position_armature=True,
    export_draco_mesh_compression_enable=True,
    export_image_format='JPEG',
    export_jpeg_quality=60,
)
print("✅ DONE:", out)
