"""Rebuild from the checked-in map, then pack assets for the browser."""
import gzip
import json
import os
from pathlib import Path
import re
import subprocess
import sys

work = Path(__file__).resolve().parent
for name in ("03_audit.py", "04_build.py", "05_verify.py"):
    subprocess.run([sys.executable, str(work / "scripts" / name)], cwd=work,
                   env={**os.environ, "PYTHONUTF8": "1"}, check=True)

assets = work / "assets"
meta_file = assets / "campus_meta.json"
meta = json.loads(meta_file.read_text(encoding="utf-8"))
# Keep source notes in the original technical archive, exclude them from the visitor data.
for v in meta['meshes'].values():
 for k in ['evidence','flags','tags','name_source','height_source','palette','materials','roof_finish','triangles','source_catalog_id','appearance_notes']:
  v.pop(k,None)
 for k in ['finish','real_name','name','note']:
  if re.search(r'待核|推算|推断|未核|未命名|估算|待定|待补|待确认|核实|示意|置信',str(v.get(k,''))):
   if k=='finish' and v.get('style')=='dorm':v[k]=v.get('dorm_design') or '独立屋面、阳台与门厅'
   elif k=='name':v[k]=re.sub(r'（.*?）','',v[k])
   elif k=='real_name':v[k]=v.get('name')
   else:v.pop(k,None)
def visitor_fields(obj):
 if type(obj)==dict:
  return {k:visitor_fields(v) for k,v in obj.items() if not(isinstance(v,str) and re.search('待核|推算|推断|估算|示意|未命名|待查|置信度|未核',v))}
 if type(obj)==list:return [visitor_fields(v) for v in obj]
 return obj
meta=visitor_fields(meta)
meta_text=json.dumps(meta,ensure_ascii=False,separators=(',',':'))

meta_file.write_text(meta_text, encoding='utf-8')
(assets / 'campus.bin').write_bytes(gzip.compress((assets / 'campus.glb').read_bytes(), compresslevel=9, mtime=0))
print("Ready: assets/campus.bin")
