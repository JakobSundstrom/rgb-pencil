#!/usr/bin/env python3
import os
from pathlib import Path
"""Bygger Bambu Studio projekt-3MF för de gula delarna (kropp A, kropp B + modifierare, koppling)."""
import json, zipfile, uuid, struct, numpy as np, trimesh, datetime
from xml.sax.saxutils import escape
STL=str(Path(__file__).resolve().parents[2] / "cad_rgb_v4_1/stl/")
BASE=os.environ.get("PENNA_3MF_BASE", "")
OUT=str(Path(__file__).resolve().parents[2] / "cad_rgb_v4_1/penna_v4_1_gula_delar_PLA_012mm.3mf")

def load(n): 
    m=trimesh.load(STL+n+".stl"); m.merge_vertices(); return m
A=load("kropp_a"); B=load("kropp_b"); M=load("kropp_b_modifierare_inserts"); K=load("koppling")

# placering (mittpunkt för objektets origo i plattkoordinater, origo = bbox-XY-centrum för alla delar)
place={"A":(88.0,100.0),"B":(168.0,100.0),"K":(128.0,170.0)}
# koppling bbox centrerad kring ~0 i xy (±9.8, ±24.7) -> ok

def mesh_xml(oid, m, uid):
    v="\n".join(f'    <vertex x="{x:.6f}" y="{y:.6f}" z="{z:.6f}"/>' for x,y,z in m.vertices)
    t="\n".join(f'    <triangle v1="{a}" v2="{b}" v3="{c}"/>' for a,b,c in m.faces)
    return f' <object id="{oid}" p:UUID="{uid}" type="model">\n  <mesh>\n   <vertices>\n{v}\n   </vertices>\n   <triangles>\n{t}\n   </triangles>\n  </mesh>\n </object>\n'
U=lambda n: f"{n:08x}-71cb-4c03-9d28-80fed5dfa1dc"
objfile='<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n'
objfile=objfile.replace(' <resources>\n','')+' <resources>\n'
for oid,m in ((1,A),(2,B),(3,M),(4,K)): objfile+=mesh_xml(oid,m,U(0x100+oid))
objfile+=' </resources>\n <build/>\n</model>\n'

today=datetime.date.today().isoformat()
main=f'''<?xml version="1.0" encoding="UTF-8"?>
<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">
 <metadata name="Application">BambuStudio-02.09.01.70</metadata>
 <metadata name="BambuStudio:3mfVersion">1</metadata>
 <metadata name="CreationDate">{today}</metadata>
 <metadata name="ModificationDate">{today}</metadata>
 <metadata name="Title">Penna RGB v4.1 - gula delar (PLA 0.12mm)</metadata>
 <resources>
  <object id="5" p:UUID="{U(5)}" type="model">
   <components>
    <component p:path="/3D/Objects/object_1.model" objectid="1" p:UUID="{U(0x201)}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>
   </components>
  </object>
  <object id="6" p:UUID="{U(6)}" type="model">
   <components>
    <component p:path="/3D/Objects/object_1.model" objectid="2" p:UUID="{U(0x202)}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>
    <component p:path="/3D/Objects/object_1.model" objectid="3" p:UUID="{U(0x203)}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>
   </components>
  </object>
  <object id="7" p:UUID="{U(7)}" type="model">
   <components>
    <component p:path="/3D/Objects/object_1.model" objectid="4" p:UUID="{U(0x204)}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>
   </components>
  </object>
 </resources>
 <build p:UUID="{U(0x300)}">
  <item objectid="5" p:UUID="{U(0x301)}" transform="1 0 0 0 1 0 0 0 1 {place['A'][0]} {place['A'][1]} 0" printable="1"/>
  <item objectid="6" p:UUID="{U(0x302)}" transform="1 0 0 0 1 0 0 0 1 {place['B'][0]} {place['B'][1]} 0" printable="1"/>
  <item objectid="7" p:UUID="{U(0x303)}" transform="1 0 0 0 1 0 0 0 1 {place['K'][0]} {place['K'][1]} 0" printable="1"/>
 </build>
</model>
'''
I4="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"
def part(pid,name,mesh,sub="normal_part",extra=""):
    return f'''    <part id="{pid}" subtype="{sub}" uuid="{U(0x400+pid)}">
      <metadata key="name" value="{name}"/>
      <metadata key="matrix" value="{I4}"/>
      <metadata key="source_file" value="{name}"/>
      <metadata key="source_object_id" value="0"/>
      <metadata key="source_volume_id" value="0"/>
      <metadata key="source_offset_x" value="0"/>
      <metadata key="source_offset_y" value="0"/>
      <metadata key="source_offset_z" value="0"/>
{extra}      <mesh_stat face_count="{len(mesh.faces)}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>
    </part>
'''
def obj(oid,name,parts,face,settings):
    s="".join(f'    <metadata key="{k}" value="{v}"/>\n' for k,v in settings.items())
    return f'''  <object id="{oid}">
    <metadata key="name" value="{name}"/>
    <metadata key="extruder" value="1"/>
{s}    <metadata face_count="{face}"/>
{parts}  </object>
'''
brim={"brim_type":"outer_only","brim_width":"5","brim_object_gap":"0.1"}
modx='      <metadata key="sparse_infill_density" value="100%"/>\n      <metadata key="sparse_infill_pattern" value="gyroid"/>\n      <metadata key="wall_loops" value="5"/>\n'
mset=obj(5,"kropp_a.stl",part(1,"kropp_a.stl",A),len(A.faces),{"wall_loops":"4",**brim})
mset+=obj(6,"kropp_b.stl",part(2,"kropp_b.stl",B)+part(3,"kropp_b_modifierare_inserts.stl",M,"modifier_part",modx),len(B.faces)+len(M.faces),{"wall_loops":"5",**brim})
mset+=obj(7,"koppling.stl",part(4,"koppling.stl",K),len(K.faces),{"wall_loops":"3","brim_type":"no_brim"})
inst=lambda oid,idn:f'''    <model_instance>
      <metadata key="object_id" value="{oid}"/>
      <metadata key="instance_id" value="0"/>
      <metadata key="identify_id" value="{idn}"/>
    </model_instance>
'''
model_settings=f'''<?xml version="1.0" encoding="UTF-8"?>
<config>
{mset}  <plate>
    <metadata key="plater_id" value="1"/>
    <metadata key="plater_name" value=""/>
    <metadata key="locked" value="false"/>
    <metadata key="filament_map_mode" value="Auto For Flush"/>
    <metadata key="filament_maps" value="1"/>
    <metadata key="filament_volume_maps" value="0"/>
{inst(5,11)}{inst(6,12)}{inst(7,13)}  </plate>
  <assemble>
  </assemble>
</config>
'''
# ---- project settings ----
z=zipfile.ZipFile(BASE); d=json.loads(z.read("Metadata/project_settings.config"))
def setall(k,v):
    old=d[k]; d[k]=[v]*len(old) if isinstance(old,list) else v
S=setall
d["print_settings_id"]="0.12mm Fin PLA gul (penna)"
d["filament_settings_id"]=["Bambu PLA Basic @BBL P2S (gul, penna)"]
d["filament_colour"]=["#F4EE2A"]
if "default_filament_colour" in d: d["default_filament_colour"]=[""]
S("layer_height","0.12"); S("initial_layer_print_height","0.2")
S("wall_sequence","outer wall/inner wall"); S("seam_position","aligned")
S("outer_wall_speed","60"); S("inner_wall_speed","140")
S("sparse_infill_pattern","gyroid"); S("sparse_infill_density","20%")
S("wall_loops","3"); S("enable_support","0")
S("brim_type","no_brim"); S("brim_width","0"); S("brim_object_gap","0.1")
S("enable_prime_tower","0")
S("top_shell_layers","8"); S("bottom_shell_layers","6")
S("curr_bed_type","Textured PEI Plate")
S("additional_cooling_fan_speed","0")
for k,v in (("nozzle_temperature","220"),("nozzle_temperature_initial_layer","220"),("textured_plate_temp","55"),("textured_plate_temp_initial_layer","55")): S(k,v)
d["different_settings_to_system"]=["","",""]
# vanliga jämna ytor: lägre acceleration på yttervägg
S("outer_wall_acceleration","3000"); S("initial_layer_acceleration","500") if "initial_layer_acceleration" in d else None
cfg=json.dumps(d,indent=4,ensure_ascii=False)
ct='''<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
 <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
 <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
 <Default Extension="png" ContentType="image/png"/>
 <Default Extension="gcode" ContentType="text/x.gcode"/>
</Types>'''
rels='''<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
 <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>'''
mrels='''<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
 <Relationship Target="/3D/Objects/object_1.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>'''
def bb(m,p): 
    b=m.bounds; return [p[0]+b[0][0],p[1]+b[0][1],p[0]+b[1][0],p[1]+b[1][1]]
plate={"bed_type":"textured_plate","filament_colors":["#F4EE2A"],"filament_ids":[0],"first_extruder":0,"is_seq_print":False,"nozzle_diameter":0.4,"version":2,
 "bbox_objects":[{"id":5,"bbox":bb(A,place['A']),"name":"kropp_a.stl","layer_height":0.12},{"id":6,"bbox":bb(B,place['B']),"name":"kropp_b.stl","layer_height":0.12},{"id":7,"bbox":bb(K,place['K']),"name":"koppling.stl","layer_height":0.12}]}
with zipfile.ZipFile(OUT,"w",zipfile.ZIP_DEFLATED) as o:
    o.writestr("[Content_Types].xml",ct); o.writestr("_rels/.rels",rels)
    o.writestr("3D/3dmodel.model",main); o.writestr("3D/_rels/3dmodel.model.rels",mrels)
    o.writestr("3D/Objects/object_1.model",objfile)
    o.writestr("Metadata/model_settings.config",model_settings)
    o.writestr("Metadata/project_settings.config",cfg)
    o.writestr("Metadata/plate_1.json",json.dumps(plate))
print("ok",OUT)
