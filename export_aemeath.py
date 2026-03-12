import bpy, os, struct, json as _json

OUTPUT_DIR = os.path.join(os.path.dirname(bpy.data.filepath), "public/assets/characters")
os.makedirs(OUTPUT_DIR, exist_ok=True)

SKIP = ['cs_','wgt','boobs','fingers','open','visor','char_grp','cs_grp',
        'cs_pos','cs_arrow','cs_spine','cs_torus','cs_sphere','cs_circle',
        'cs_box','cs_foot','cs_hand','cs_half','cs_curve','cs_user','cs_base',
        'cock','properties','- cock','rig_e','tongue_rig','r5sword','r5scabbard',
        'eaimisi','prop','mech (nsfw)','futa','cock proxy']

KEEP_COLLECTIONS = ['_head','body','aemeath default','school uniform','weapon','extra','prop']

def should_skip(name):
    lower = name.lower()
    return any(s in lower for s in SKIP)

def enable_all(lc):
    lc.exclude = False
    lc.hide_viewport = False
    for c in lc.children: enable_all(c)

enable_all(bpy.context.view_layer.layer_collection)
for obj in bpy.data.objects:
    obj.hide_set(False)
    obj.hide_viewport = False
for obj in bpy.data.objects:
    for mod in obj.modifiers:
        if mod.type in ('SURFACE_DEFORM','MESH_DEFORM'):
            mod.show_render = False
            mod.show_viewport = False

bpy.context.view_layer.update()
depsgraph = bpy.context.evaluated_depsgraph_get()

targets = []
for obj in bpy.data.objects:
    if obj.type != 'MESH': continue
    if should_skip(obj.name): continue
    col_names = [c.name.lower() for c in obj.users_collection]
    if any(k in ' '.join(col_names) for k in KEEP_COLLECTIONS):
        targets.append(obj)

print(f"Exporting {len(targets)} meshes:")
for t in targets: print(f"  - {t.name}")

master = bpy.context.scene.collection
baked_objects = []

for obj in targets:
    try:
        eval_obj = obj.evaluated_get(depsgraph)
        baked_mesh = bpy.data.meshes.new_from_object(eval_obj)
        baked_mesh.name = obj.name
        new_obj = bpy.data.objects.new(obj.name, baked_mesh)
        new_obj.matrix_world = obj.matrix_world.copy()
        for mat in obj.data.materials:
            new_obj.data.materials.append(mat)
        master.objects.link(new_obj)
        baked_objects.append(new_obj)
        print(f"  ✅ {obj.name}")
    except Exception as e:
        print(f"  ❌ {obj.name}: {e}")

for obj in bpy.data.objects: obj.select_set(False)
for obj in baked_objects:
    try: obj.select_set(True)
    except: pass

out = os.path.join(OUTPUT_DIR, "aemeath.glb")
bpy.ops.export_scene.gltf(
    filepath=out, use_selection=True, export_format='GLB',
    export_apply=False, export_animations=False,
    export_draco_mesh_compression_enable=False,
    export_image_format='JPEG', export_jpeg_quality=95,
)

# Strip .001 suffixes
with open(out,'rb') as f: raw = f.read()
jl = struct.unpack_from('<I',raw,12)[0]
gltf = _json.loads(raw[20:20+jl])
for n in gltf['nodes']:
    if n.get('name','').endswith('.001'): n['name'] = n['name'][:-4]
for m in gltf['meshes']:
    if m.get('name','').endswith('.001'): m['name'] = m['name'][:-4]
jb = _json.dumps(gltf, separators=(',',':')).encode()
while len(jb)%4: jb += b' '
bc = raw[20+jl:]
with open(out,'wb') as f:
    f.write(struct.pack('<III',0x46546C67,2,12+8+len(jb)+len(bc)))
    f.write(struct.pack('<II',len(jb),0x4E4F534A))
    f.write(jb); f.write(bc)
print(f"DONE: {out}")
