# PROTOTYPE - NOT FOR PRODUCTION
"""Pulls the pictures out of a .glb. immagini.py model.glb folder"""
import sys,json,struct
f,o=sys.argv[1:3]; b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); c=20+n+8
for k,i in enumerate(j['images']):
    if 'bufferView' in i:
        v=j['bufferViews'][i['bufferView']]; open(f"{o}/{i['name']}.{i['mimeType'][6:]}",'wb').write(b[c+v.get('byteOffset',0):][:v['byteLength']])
print(json.dumps(j['materials'])[:1500]); print([x.get('name') for x in j['nodes']][:60]); print(j.get('skins') and len(j['skins'][0]['joints']))
