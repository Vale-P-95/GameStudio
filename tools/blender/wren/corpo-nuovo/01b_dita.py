"""giunture delle dita della mano sinistra dalla posa trovata -> mano_ossa.npz"""
import sys,os,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import mh
z=np.load('posa.npz');N=list(mh.carica()['nomi'])
np.savez('mano_ossa.npz',**{k:np.array([z['H'][N.index(f'finger{i}-{j}.L')] for j in(1,2,3)]+[z['T'][N.index(f'finger{i}-3.L')]]) for i,k in enumerate(('thumb','f_index','f_middle','f_ring','f_pinky'),1)})
