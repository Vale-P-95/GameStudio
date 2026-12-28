import sys;sys.path.insert(0,'/tmp/wren-corpo')
from atti import *
s,co,r=scena('/tmp/wren-corpo/wren_rig.blend',520,760,8)
def p0():pass
def p1():[alza(r,L,95) for L in'LR']
def p2():
    [abbassa(r,L,18) for L in'LR'];[gomito(r,L,110) for L in'LR'];dita(r,'R',1);dita(r,'L',.9)
def p3():
    [abbassa(r,L,20) for L in'LR'];[avanti(r,L,60) for L in'LR'];gira_mano(r,'R',80);gira_mano(r,'L',-80);dita(r,'R',.35)
def p4():
    [(anca(r,L,85),ginocchio(r,L,105),piede(r,L,-20)) for L in'LR'];abbassa_bacino(r,-.36);[(abbassa(r,L,20),avanti(r,L,40)) for L in'LR']
def p5():busto(r,(0,0,1),40);testa(r,(0,0,1),-40);[giacca(r,k,g,g*1.2) for k,g in(('FL',25),('FR',12),('SL',14),('SR',10),('B',18))];[abbassa(r,L,25) for L in'LR']
def p6():p1()
def p7():p2()
def p8():
    [abbassa(r,L,18) for L in'LR'];[avanti(r,L,25) for L in'LR'];[gomito(r,L,60) for L in'LR'];gira_mano(r,'R',70);dita(r,'R',.75,.8);dita(r,'L',.45)
def p9():[alza(r,L,55) for L in'LR']
sel=[int(x) for x in sys.argv[1].split(',')]
for i,(f,v) in enumerate(((p0,(25,.3,5.2,(0,0,.92))),(p1,(15,.2,3.6,(0,0,1.3))),(p2,(20,.2,2.8,(0,0,1.2))),(p3,(-35,.2,3.0,(0,-.1,1.2))),(p4,(50,.3,4.4,(0,0,.65))),(p5,(25,.2,3.2,(0,0,1.2))),(p6,(160,.2,3.6,(0,0,1.3))),(p7,(-60,.1,1.6,(-.25,-.1,1.15))),(p8,(-20,.25,1.2,(-.2,-.25,1.12))),(p9,(15,.2,2.4,(0,0,1.25))),(p1,(15,.1,2.0,(0,0,1.3))))):
    if i not in sel:continue
    S.azzera(r);f();S.aiuti(r);guarda(co,*v);s.render.filepath=f'/tmp/wren-corpo/po_{i}.png';bpy.ops.render.render(write_still=True)
