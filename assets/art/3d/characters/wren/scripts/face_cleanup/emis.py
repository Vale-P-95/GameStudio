import bpy
for m in bpy.data.materials:
    if not m.use_nodes: continue
    nt=m.node_tree; b=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not b: continue
    out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    lk=b.inputs['Base Color'].links
    if lk:
        e=nt.nodes.new('ShaderNodeEmission'); nt.links.new(lk[0].from_socket,e.inputs[0]); nt.links.new(e.outputs[0],out.inputs[0])
