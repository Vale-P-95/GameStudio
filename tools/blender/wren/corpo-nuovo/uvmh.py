"""Mappa stesa di MakeHuman, suddivisa come la maglia: un valore UV per angolo di faccia (stesso ordine di vol.npz)"""
import numpy as np;import mh;from maglia import suddividi
def uv():
    m=mh.carica();ft=m['FT'];u,i=np.unique(ft,return_inverse=True);ft=i.reshape(ft.shape);S,G=suddividi(ft,len(u));return S@m['VT'][u],G   # punti UV, facce
