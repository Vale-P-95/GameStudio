import json, sys
out = sys.argv[1]
def grad(pts):
    return {"interpolation":1,"type":"Gradient","points":[{"pos":p,"r":c[0],"g":c[1],"b":c[2],"a":1} for p,c in pts]}
def node(name,type_,x,y,params): return {"name":name,"type":type_,"node_position":{"x":x+260,"y":y+140},"parameters":params}
def conn(a,ap,b,bp): return {"from":a,"from_port":ap,"to":b,"to_port":bp}
def material(name):
    return node("Material","material",620,20,{"albedo_color":{"r":1,"g":1,"b":1,"a":1,"type":"Color"},"metallic":0,"roughness":1,"emission_energy":1,"normal":1,"ao":1,"depth_scale":0.5,"flags_transparent":False,"sss":0,"size":10})
def graph(nodes,conns,label):
    return {"type":"graph","label":label,"name":label,"node_position":{"x":0,"y":0},"parameters":{},"nodes":nodes,"connections":conns}

# Pelo fulvo: venature verticali (ciocche) + macchie fbm
fur_nodes=[
 node("perlin_strands","perlin",0,0,{"scale_x":48,"scale_y":3,"iterations":4,"persistence":0.6}),
 node("fbm_patches","fbm2",0,180,{"noise":2,"scale_x":5,"scale_y":5,"folds":0,"iterations":5,"persistence":0.55,"offset":0}),
 node("blend_fur","blend",200,80,{"blend_type":4,"amount":0.65}),
 node("colorize_albedo","colorize",400,-40,{"gradient":grad([(0,(0.20,0.08,0.03)),(0.45,(0.42,0.18,0.06)),(0.8,(0.58,0.30,0.11)),(1,(0.72,0.45,0.20))])}),
 node("colorize_rough","colorize",400,90,{"gradient":grad([(0,(0.95,0.95,0.95)),(1,(0.70,0.70,0.70))])}),
 node("normal_fur","normal_map2",400,220,{"buffer":1,"param2":0,"size":10,"strength":0.6}),
 material("Material"),
]
fur_conns=[conn("fbm_patches",0,"blend_fur",0),conn("perlin_strands",0,"blend_fur",1),
 conn("blend_fur",0,"colorize_albedo",0),conn("blend_fur",0,"colorize_rough",0),conn("blend_fur",0,"normal_fur",0),
 conn("colorize_albedo",0,"Material",0),conn("colorize_rough",0,"Material",2),conn("normal_fur",0,"Material",4),conn("blend_fur",0,"Material",6)]
json.dump(graph(fur_nodes,fur_conns,"bonnacon_pelo"),open(out+"/bonnacon_pelo.ptex","w"),indent=1)

# Corno/zoccolo: anelli orizzontali + fbm
horn_nodes=[
 node("perlin_rings","perlin",0,0,{"scale_x":2,"scale_y":40,"iterations":3,"persistence":0.5}),
 node("fbm_grain","fbm2",0,180,{"noise":2,"scale_x":12,"scale_y":12,"folds":0,"iterations":4,"persistence":0.5,"offset":0}),
 node("blend_horn","blend",200,80,{"blend_type":2,"amount":0.7}),
 node("colorize_albedo","colorize",400,-40,{"gradient":grad([(0,(0.08,0.05,0.03)),(0.5,(0.24,0.15,0.09)),(1,(0.50,0.38,0.25))])}),
 node("colorize_rough","colorize",400,90,{"gradient":grad([(0,(0.65,0.65,0.65)),(1,(0.40,0.40,0.40))])}),
 node("normal_horn","normal_map2",400,220,{"buffer":1,"param2":0,"size":10,"strength":0.8}),
 material("Material"),
]
horn_conns=[conn("perlin_rings",0,"blend_horn",0),conn("fbm_grain",0,"blend_horn",1),
 conn("blend_horn",0,"colorize_albedo",0),conn("blend_horn",0,"colorize_rough",0),conn("blend_horn",0,"normal_horn",0),
 conn("colorize_albedo",0,"Material",0),conn("colorize_rough",0,"Material",2),conn("normal_horn",0,"Material",4),conn("blend_horn",0,"Material",6)]
json.dump(graph(horn_nodes,horn_conns,"bonnacon_corno"),open(out+"/bonnacon_corno.ptex","w"),indent=1)
print("ok")
