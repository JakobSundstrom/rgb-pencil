from pathlib import Path
import json, math, sys
from OCP.STEPControl import STEPControl_Reader
from OCP.gp import gp_Ax2,gp_Pnt,gp_Dir,gp_Trsf,gp_Vec
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo,HLRBRep_HLRToShape
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE, TopAbs_SOLID
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GCPnts import GCPnts_QuasiUniformDeflection
from OCP.TopoDS import TopoDS

STEP=str(Path(__file__).resolve().parents[2] / "cad_rgb_v4_1/penna_rgb_v4_1_assembly_med_elektronik.step")
r=STEPControl_Reader(); r.ReadFile(STEP); r.TransferRoots(); root=r.OneShape()
solids=[]
e=TopExp_Explorer(root,TopAbs_SOLID)
while e.More(): solids.append(TopoDS.Solid(e.Current())); e.Next()

# index -> key, z0, z1 (assembled)
PARTS=[("spets",0,-1.0,89.4),("kropp_a",1,60,255),("koppling",2,230.3,279.7),("kropp_b",3,255,452),
 ("esp",11,422.8,445.8),("kond1",12,422.8,434.8),("kond2",13,435.3,447.3),("d4001",14,432.5,449.5),
 ("d5819",15,447.6,450.4),("ptc",18,452.5,456.1),("tvs",19,444.5,454.5),
 ("encoder",7,458.2,484.7),("hylsa",4,450,472),("skruv1",20,444.4,466),("skruv2",21,444.4,466),
 ("mutter",8,466.7,469.2),("ledring",9,466.7,469.9),("reflektor",6,468.3,469.3),("schims",10,484.7,486.7),("sudd",5,471,500)]
GAP={"kropp_a":13,"koppling":13,"kropp_b":13,"esp":18,"kond1":6,"kond2":6,"d4001":6,"d5819":6,"ptc":6,"tvs":6,
 "encoder":18,"hylsa":16,"skruv1":13,"mutter":13,"ledring":12,"reflektor":13,"schims":13,"sudd":12}
def build(vd=(0.5,-0.62,0.42), extra=None):
    vd=gp_Dir(*vd)
    proj=HLRAlgo_Projector(gp_Ax2(gp_Pnt(0,0,0),vd,gp_Dir(0,0,1)))
    out={}; cur=0.0
    for key,idx,z0,z1 in PARTS:
        if key=="skruv2": shift=out["skruv1"]["shift"]
        else:
            g=GAP.get(key,0); n0=cur+g; shift=n0-z0
            cur=z1+shift
        t=gp_Trsf(); t.SetTranslation(gp_Vec(0,0,shift))
        s=BRepBuilderAPI_Transform(solids[idx],t,True).Shape()
        a=HLRBRep_Algo(); a.Add(s); a.Projector(proj); a.Update(); a.Hide()
        h=HLRBRep_HLRToShape(a)
        cats={}
        for cn,fn in [("V","VCompound"),("Rg1","Rg1LineVCompound"),("RgN","RgNLineVCompound"),("O","OutLineVCompound")]:
            c=getattr(h,fn)(); L=[]
            if c is not None and not c.IsNull():
                ex=TopExp_Explorer(c,TopAbs_EDGE)
                while ex.More():
                    cv=BRepAdaptor_Curve(TopoDS.Edge(ex.Current()))
                    d=GCPnts_QuasiUniformDeflection(cv,0.03)
                    if d.IsDone():
                        pts=[(d.Value(i).X(),d.Value(i).Y()) for i in range(1,d.NbPoints()+1)]
                        L.append(pts)
                    ex.Next()
            cats[cn]=L
        out[key]={"shift":shift,"z0":z0+shift,"z1":z1+shift,"cats":cats}
        print(key,round(shift,1),{k:len(v) for k,v in cats.items()},flush=True)
    return out
if __name__=="__main__":
    d=build()
    json.dump(d,open("geom.json","w"))

def hlr(shape, ax2, defl=0.03):
    a=HLRBRep_Algo(); a.Add(shape); a.Projector(HLRAlgo_Projector(ax2)); a.Update(); a.Hide()
    h=HLRBRep_HLRToShape(a); cats={}
    for cn,fn in [("V","VCompound"),("Rg1","Rg1LineVCompound"),("RgN","RgNLineVCompound"),("O","OutLineVCompound")]:
        c=getattr(h,fn)(); L=[]
        if c is not None and not c.IsNull():
            ex=TopExp_Explorer(c,TopAbs_EDGE)
            while ex.More():
                cv=BRepAdaptor_Curve(TopoDS.Edge(ex.Current()))
                d=GCPnts_QuasiUniformDeflection(cv,defl)
                if d.IsDone(): L.append([(d.Value(i).X(),d.Value(i).Y()) for i in range(1,d.NbPoints()+1)])
                ex.Next()
        cats[cn]=L
    return cats
