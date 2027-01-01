# SPDX-License-Identifier: Apache-2.0
"""CPU Blender four-way ablation, original synthetic optical calibration scene.
Run: blender -b -t 4 -P frameworks/optigram/render_poc.py -- /absolute/out
"""
import bpy, math, sys
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.seed=17
s.cycles.use_denoising=False;s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100
s.view_settings.view_transform='AgX'
s.world.color=(.22,.22,.22)
def mat(name,col,rough=.55):
    m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough
    return m
def cube(name,loc,scale,material):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(material);return o
dark=mat('charcoal',(.035,.04,.05));light=mat('ivory',(.72,.66,.50));floor=mat('concrete',(.20,.23,.25))
wood=mat('terracotta',(.36,.14,.065));blue=mat('blue gray',(.13,.24,.30))
cube('floor',(0,5,-.12),(13,15,.2),floor)
cube('back wall',(0,11,2),(13,.15,5),blue)
# Equal projected-size patterned boards at three distances, separated in view.
for i,(z,proj) in enumerate([(2.,-.25),(4.,0),(8.,.25)]):
    x=proj*z; w=.20*z; h=.23*z
    center=1.25
    cube(f'board{i}',(x,z,center),(w,.027,h),dark)
    for j in range(8):
        cube(f'bar{i}-{j}',(x-w/2+(j+.5)*w/8,z-.025,center),(w/16,.018,h*.78),light)
    cube(f'stand{i}',(x,z,center/2-h/4),(.045*z,.10,center-h/2),wood)
    cube(f'plinth{i}',(x,z,.05),(w*.75,.16*z,.10),wood)
bpy.ops.object.camera_add(location=(0,0,1.25),rotation=(math.pi/2,0,0));cam=bpy.context.object;s.camera=cam
cam.data.lens=45;cam.data.sensor_width=36;cam.data.dof.focus_distance=4.;cam.data.dof.aperture_fstop=2.8
# Fixed broad primary illumination; matched across all four conditions.
bpy.ops.object.light_add(type='AREA',location=(-3,2,4));key=bpy.context.object;key.data.energy=850;key.data.shape='DISK';key.data.size=4
from mathutils import Vector
key.rotation_euler=(Vector((0,5,1))-key.location).to_track_quat('-Z','Y').to_euler()
medium=bpy.data.materials.new('homogeneous weak scattering volume');medium.use_nodes=True
nodes=medium.node_tree.nodes;nodes.clear();v=nodes.new('ShaderNodeVolumeScatter');v.inputs['Density'].default_value=.014;v.inputs['Anisotropy'].default_value=0
o=nodes.new('ShaderNodeOutputMaterial');medium.node_tree.links.new(v.outputs['Volume'],o.inputs['Volume'])
vol=cube('medium',(0,5,2),(16,12,8),medium)
for name,atm,focus in [('A_baseline',False,False),('B_atmosphere',True,False),('C_focus',False,True),('D_combined',True,True)]:
    vol.hide_render=not atm;cam.data.dof.use_dof=focus;s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
