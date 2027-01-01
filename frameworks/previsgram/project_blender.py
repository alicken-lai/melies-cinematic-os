# SPDX-License-Identifier: Apache-2.0
"""Blender mesh/camera projection exporter; run with blender -b --python."""
import bpy, sys, json, math, pathlib
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
root=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(root))
from previs import sample,timeline
args=sys.argv[sys.argv.index("--")+1:]
p=json.loads(pathlib.Path(args[0]).read_text())
if p.get("audio_route")!="silent": raise ValueError("Only silent fixture render is implemented; preserve authorized audio externally")
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.resolution_x=480; scene.render.resolution_y=270; scene.render.resolution_percentage=100
scene.render.fps=24
objs=[]
def mesh(name,kind,location,scale,color,lamp=False,rot=0):
    if kind=="cone": bpy.ops.mesh.primitive_cone_add(vertices=20,radius1=1,radius2=.54,depth=2,location=location)
    elif kind=="cylinder": bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=1,depth=2,location=location)
    else: bpy.ops.mesh.primitive_cube_add(size=2,location=location)
    o=bpy.context.object; o.name=name; o.scale=scale; o.rotation_euler.z=rot
    material=bpy.data.materials.new(name);material.diffuse_color=(*[x/255 for x in color],1);o.data.materials.append(material)
    objs.append((o,Vector(location),color,lamp))
mesh("plinth","cube",(0,0,.15),(1.5,1.2,.15),(91,109,121))
mesh("base","cylinder",(0,0,.38),(.58,.58,.08),(156,159,148),True)
mesh("stem","cylinder",(0,0,1.18),(.09,.09,.77),(192,163,103),True)
mesh("shade","cone",(0,0,2.12),(.72,.72,.36),(164,177,180),True)
mesh("cap","cylinder",(0,0,2.49),(.18,.18,.035),(194,169,113),True)
mesh("book","cube",(-1.02,-.63,.43),(.38,.26,.09),(89,137,136),False,.15)
mesh("book edge","cube",(-1.02,-.63,.445),(.35,.23,.055),(204,204,180),False,.15)
bpy.ops.object.camera_add(); cam=bpy.context.object; cam.name="PREVIS View";scene.camera=cam;cam.data.sensor_width=36;cam.data.sensor_fit="HORIZONTAL"
bpy.ops.object.light_add(type="SUN"); sun=bpy.context.object; sun.name="Directional key";sun.data.energy=2
frames=[]
def point(v):
    q=world_to_camera_view(scene,cam,v)
    return [round(q.x*480,2),round((1-q.y)*270,2),round(q.z,3)]
for s,(a,b) in zip(p["shots"],timeline(p)):
    for f in range(a,b):
        u=(f-a)/max(1,b-a-1);eye,pos=sample(s,u)
        cam.location=eye; cam.rotation_euler=(Vector(s["target"])-cam.location).to_track_quat("-Z","Y").to_euler();cam.data.lens=s["lens"]
        cam.data.dof.focus_distance=s["focus_m"]
        for o,loc,col,lamp in objs:
            o.location=loc+(Vector(pos) if lamp else Vector((0,0,0)))
        bpy.context.view_layer.update()
        polys=[]
        light=Vector(s["light"]).normalized()
        for o,loc,col,lamp in objs:
            coords=[point(o.matrix_world@v.co) for v in o.data.vertices]
            normalmat=o.matrix_world.to_3x3().inverted().transposed()
            for face in o.data.polygons:
                vs=[coords[i] for i in face.vertices]
                if min(v[2] for v in vs)<=.1:continue
                normal=(normalmat@face.normal).normalized()
                vworld=o.matrix_world@face.center
                if normal.dot(cam.location-vworld)<=0:continue
                shade=.42+.58*max(0,normal.dot(light))
                color=col if not(s["lit"] and o.name=="shade") else (245,190,95)
                rgb=[int(v*shade) for v in color]
                polys.append([round(sum(v[2] for v in vs)/len(vs),3),rgb,[[v[0],v[1]] for v in vs]])
        grid=[]
        for n in range(-5,6):
            for v,w in [((n,-5,0),(n,5,0)),((-5,n,0),(5,n,0))]:
                x,y=point(Vector(v)),point(Vector(w))
                if min(x[2],y[2])>.2:grid.append([x[:2],y[:2]])
        frames.append(dict(id=s["id"],purpose=s["purpose"],frame=f,polys=sorted(polys,reverse=True,key=lambda x:x[0]),grid=grid,lit=s["lit"],lens=s["lens"]))
    # Store actual camera/object animation keyframes at each cut boundary for inspection.
    for f,u in [(a,0),(b-1,1)]:
        eye,pos=sample(s,u);cam.location=eye;cam.rotation_euler=(Vector(s["target"])-cam.location).to_track_quat("-Z","Y").to_euler();cam.data.lens=s["lens"]
        cam.keyframe_insert("location",frame=f+1);cam.keyframe_insert("rotation_euler",frame=f+1);cam.data.keyframe_insert("lens",frame=f+1)
        for o,loc,col,lamp in objs:
            if lamp:o.location=loc+Vector(pos);o.keyframe_insert("location",frame=f+1)
scene.frame_start=1;scene.frame_end=720
pathlib.Path(args[1]).write_text(json.dumps(frames,separators=(",",":")))
# Scene is an editable blocking aid; exported samples are authoritative for shot cuts.
if len(args)>2:bpy.ops.wm.save_as_mainfile(filepath=str(pathlib.Path(args[2]).resolve()))
