"""The sheet of the prototype: bare host on the left, grown on the right, same camera."""
import sys
from PIL import Image, ImageDraw, ImageFont
src,out=sys.argv[1:3]
W,H,B=640,360,24
R=[("tail_map_007.png","tail_tech_007.png","Coda di prova: rilievo dipinto | scaglie cresciute"),
("roof_map_022.png","roof_tech_022.png","Tetto di prova: rilievo dipinto | scandole"),
("r/tarantasio_senza_fianco.png","r/tarantasio_con_fianco.png","TARANTASIO, fianco: gioco oggi | con le celle"),
("r/tarantasio_senza_dorso.png","r/tarantasio_con_dorso.png","TARANTASIO, dorso: oggi | con le celle"),
("r/tarantasio_moto_Walk_front_lower.L_senza.png","r/tarantasio_moto_Walk_front_lower.L_con.png","TARANTASIO, gomito a meta' passo: oggi | con le celle"),
("r/tetto_senza_falda.png","r/tetto_con_falda.png","CASA DELL'ERBORISTA, falda: oggi | con le tavole")]
sheet=Image.new("RGB",(2*(2*W+8),3*(H+B)),"white"); d=ImageDraw.Draw(sheet); f=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",15)
for i,(a,b,t) in enumerate(R):
    x,y=(i%2)*(2*W+8),(i//2)*(H+B)
    for k,p in enumerate((a,b)): sheet.paste(Image.open(f"{src}/{p}").convert("RGB").resize((W,H),Image.LANCZOS),(x+k*W,y+B))
    for k,s in enumerate(t.split(" | ")): d.text((x+k*W+6,y+3),s,"black",font=f)
for q in range(88,40,-4):
    sheet.save(out,quality=q,subsampling=0)
    import os
    if os.path.getsize(out)<690000: print(q,os.path.getsize(out),sheet.size); break
