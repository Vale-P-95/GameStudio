"""Mette nel personaggio le texture rifinite e scurisce i denti, che fra le labbra chiuse facevano una fessura chiara. uso: entra.blend esce.blend cartella"""
import bpy,sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); d=sys.argv[3]
for i in bpy.data.images:
    for a,b in (('T_colore_','T_colore_x'),('f_normale','f_normale_x'),('T_rugosita','T_rugosita_x'),('f_occhio','f_occhio_x'),('W_colore','W_colore_x')):
        if a in i.filepath: i.filepath=f'{d}/{b}.png'; i.reload()
b=next(n for n in bpy.data.materials['wren_denti'].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
c=b.inputs['Base Color']; print('OK denti',c.default_value[:],bool(c.links)); c.default_value=[x*.30 for x in c.default_value[:3]]+[1]; b.inputs['Specular IOR Level'].default_value=.15
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2],compress=False)
