import bpy, os
new=bpy.data.images.load(os.environ['BC'])
for m in bpy.data.materials:
    if m.node_tree:
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE' and n.image and n.image.name.startswith(os.environ['BCNAME']): n.image=new
