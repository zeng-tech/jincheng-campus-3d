"""Build from the audited GeoJSON. Re-run 03_audit.py after every source change."""
from meshkit import *
from architecture import decorate
from grounds import place_site,build_site_textures
from special import reference,reference_textures
from yanchu import make_yanchu,yanchu_textures
from side_entries import add_side_entries
from gate import make_gate,gate_textures
from recreation import decorate_life,build_life_textures
from campus_halls import decorate_hall,build_hall_textures
from textures import build_textures
from pyproj import Transformer
import hashlib
pr=read('data/projection.json')
fc=read('data/campus.geojson')
audit=read('docs/audit.json')
assert audit['geojson_sha256']==hashlib.sha256((root/'data/campus.geojson').read_bytes()).hexdigest()
tr=Transformer.from_crs(4326,pr['proj'],always_xy=True)
records=[(f['id'],f['properties'],sh.transform(shape(f['geometry']),tr.transform,interleaved=False)) for f in fc['features']]
byid={k:g for k,t,g in records}
out=root/'assets';out.mkdir(exist_ok=True)
w=Writer({**build_textures(),**reference_textures(),**gate_textures(),**yanchu_textures(),**build_site_textures(),**build_hall_textures(),**build_life_textures()})
print('AEQD / 1 m = 1 world unit. X east, Y up, -Z north')
print('PBR textures',len(w.tex),'materials / emission map',sum(v[1] is not None for v in w.tex.values()))
gate,gate_zone=make_gate(byid)
exitgate,exit_zone=make_yanchu(byid)
zh,zh_zone=reference(byid)
stats=place_site(w,records,byid['way/612460513'],[gate_zone,exit_zone,zh_zone])
w.add(gate);w.add(exitgate);w.add(zh)
# Standalone export at the same metre origin as the campus, with no geographic feature insertions.
single=Writer(w.tex)
single.doc["asset"]["copyright"]="Jincheng reference reconstruction · supplied photos and video · Esri World Imagery positioning"
single.add(zh)
single.save(out/'zhishan_reference.glb')
from residences import buildings
for fid,entry,g in buildings(audit,byid):
    oid=entry['osm_id']
    name='bldg_'+str(oid)+'_'+re.sub(r'[^\w]+','',entry['name'])
    if 'block_index' in entry:name+='_row'+str(entry['block_index']+1)
    p=g.centroid
    obj=Object(name,'building',fid,center=[p.x,-p.y],area_m2=g.area,radius=g.minimum_bounding_radius if hasattr(g,'minimum_bounding_radius') else sh.minimum_bounding_radius(g),**entry)
    if oid in (849768658,770814067,770814728,770814729):tops=decorate_hall(obj,g,entry,byid)
    elif entry['style'] in ('gym','dorm','canteen'):tops=decorate_life(obj,g,entry,byid)
    else:tops=decorate(obj,g,entry,byid['way/770814725'])
    if entry['style'] in ('gym','canteen'):
        from campus_life_detail import decorate_detail
        decorate_detail(obj,g,entry,byid)
    if oid in (770814728,770814729):add_side_entries(obj,g,oid)
    obj.data['body_apex_m']=round(float(max(v[1] for rows in obj.batches.values() for v in rows)),3)
    obj.data['roof_apex_m']=max([obj.data['body_apex_m']]+[t.data['roof_apex_m'] for t in tops])
    w.add(obj)
    for crown in tops:w.add(crown)
    print(name, '%.1f m²'%g.area,'courts',entry['holes'])
print('导出二进制 glTF 2.0')
w.save(out/'campus.glb')
meta=dict(projection=pr,source='© OpenStreetMap contributors / ODbL 1.0',
    conventions='1 unit = 1 metre. height_m is the main roof line, body_apex_m excludes dome skins, roof_apex_m includes inferred domes. [推断补全] textures, levels, road symbols, plantings.',
    source_counts=audit['counts'],counts={**audit['counts'],'building':sum(t['kind']=='building' for t in w.records.values())},**stats,meshes=w.records)
(out/'campus_meta.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf8')
print('campus.glb %.2f MB'%((out/'campus.glb').stat().st_size/1e6),len(w.records),'meshes')
print('campus_meta.json /',meta['counts']['building'],'building records')
