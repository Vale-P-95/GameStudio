"""Regola delle forme correttive per il gioco (limb_correctives.gd): angoli, direzioni e inverse, in assi glTF. Scrive correttive.json"""
import json,sys,os,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from ossa import *;from glb import gira
def dati(g):
    o=[]
    for zo,b,y,ref in(('gomito','DEF-forearm',u(G['polso']-G['gomito']),J0['gomito_asse']),('ginocchio','DEF-shin',u(G['caviglia']-G['ginocchio']),X_)):
        ks=sorted([k for k in g.K if k.startswith(zo+'_')],key=lambda k:float(k.split('_')[1]));o.append(dict(zone=zo,bone=b,axis=gira(ref).tolist(),along=gira(y).tolist(),angles=[float(k.split('_')[1]) for k in ks],shapes=[f'cor_{k}' for k in ks]))
    for zo,b,y in(('spalla','DEF-upper_arm',A1),('anca','DEF-thigh',u(G['ginocchio']-G['anca'])),('polso','DEF-hand',u(MAN['f_middle'][0]-G['polso']))):
        ks=[k for k in g.K if k.startswith(zo+'_')];d=dict(zone=zo,bone=b,along=gira(y).tolist(),centres=gira(g.R[zo+'_c']).tolist(),inverse=g.R[zo+'_i'].tolist(),shapes=[f'cor_{k}' for k in ks])
        if zo=='spalla':d['parent']='DEF-shoulder'
        o.append(d)
    return dict(zones=o)
