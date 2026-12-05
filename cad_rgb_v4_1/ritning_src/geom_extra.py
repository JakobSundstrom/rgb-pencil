import json
from geom import *
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Compound
d=build(); 
vd=gp_Dir(0.5,-0.62,0.42)
ax=gp_Ax2(gp_Pnt(0,0,0),vd,gp_Dir(0,0,1))
# assembled mini (7 main parts)
cb=BRep_Builder(); comp=TopoDS_Compound(); cb.MakeCompound(comp)
for i in [0,1,2,3,4,5,6]: cb.Add(comp,solids[i])
mini=hlr(comp,ax)
# end view of kropp_b from +z
endv=hlr(solids[3],gp_Ax2(gp_Pnt(0,0,0),gp_Dir(0,0,1),gp_Dir(1,0,0)))
# end view also of hylsa? keep B
json.dump({"parts":d,"mini":mini,"end":endv,"k":float(__import__('math').sqrt(1-vd.Z()**2))},open("geom.json","w"))
print("ok",{k:len(v) for k,v in mini.items()},{k:len(v) for k,v in endv.items()}, vd.Z())
