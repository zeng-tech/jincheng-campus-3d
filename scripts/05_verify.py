"""Read GLB binary data back. Compare bottom triangle unions against original GIS rings."""
import numpy as np, json, struct, pathlib
from pyproj import Transformer
import shapely as sh
from shapely.geometry import shape
from meshkit import parts,root,read
raw=(root/'assets/campus.glb').read_bytes()
_,ver,L,N=struct.unpack_from('<4sIII',raw)
assert len(raw)==L and ver==2 and raw[:4]==b'glTF'
doc=json.loads(raw[20:20+N])
meta=read('assets/campus_meta.json')
assert {o['name'] for o in doc['meshes']}==set(meta['meshes'])
tr=Transformer.from_crs(4326,meta['projection']['proj'],always_xy=True)
geos={f['id']:sh.transform(shape(f['geometry']),tr.transform,interleaved=False) for f in read('data/campus.geojson')['features']}
def xyz(i):
    acc=doc['accessors'][i];view=doc['bufferViews'][acc['bufferView']]
    return np.frombuffer(raw,dtype='<f4',offset=N+28+view['byteOffset'],count=acc['count']*3).reshape(-1,3)
from residences import buildings,GROUPS
plans={e['catalog_id']:(fid,g) for fid,e,g in buildings(read('docs/audit.json'),geos)}
assert len(plans)==53
out=[];plots=[];low=[]
for mesh in doc['meshes']:
    rec=meta['meshes'][mesh['name']]
    if rec['kind']!='building':continue
    fid,g=plans[rec['catalog_id']]
    assert fid==rec['source'] and geos[fid].covers(g)
    if rec['osm_id'] in GROUPS:assert not g.interiors and 'display_outline' in rec
    v=np.concatenate([xyz(q['attributes']['POSITION']) for q in mesh['primitives']]).astype('f8')
    tris=v.reshape(-1,3,3)
    base=tris[np.all(tris[:,:,1]==0,axis=1)]
    surface=sh.union_all(sh.polygons(base[:,:,[0,2]]*[1,-1]))
    assert surface.is_valid
    d=surface.boundary.hausdorff_distance(g.boundary)
    delta=g.symmetric_difference(surface).area
    holes=sum(len(p.interiors) for p in parts(surface))
    assert d<.001 and holes==rec['holes'] and delta/g.area<.00001,(rec['source'],d,holes,delta)
    plots.append(surface)
    if rec['style']=='dorm' and rec['levels']<10:
        assert holes==0 and surface.geom_type=='Polygon' and rec['dorm_entry_centres']
        # A convex hull includes the roof, balconies, entrance steps and canopies.
        low.append(sh.multipoints(v[:,[0,2]]).convex_hull)
    out.append(dict(catalog_id=rec['catalog_id'],source=rec['source'],mesh=mesh['name'],holes=holes,max_boundary_difference_m=d,
       source_area_m2=g.area,glb_area_m2=surface.area,symmetric_difference_m2=delta))
assert len(out)==len(plans)==meta['counts']['building']
assert len({r['catalog_id'] for r in out})==len(plans)
assert len({r['source'] for r in out})==len(read('docs/audit.json')['entries'])
assert len(low)==32
gap=min(a.distance(b) for i,a in enumerate(low) for b in low[i+1:])
assert gap>0, gap
print('独栋多层宿舍',len(low),'含楼梯阳台等最小净距下界',round(gap,2),'米')
result=dict(low_dorms=len(low),minimum_dorm_gap_m=gap,source_buildings=46,buildings=len(out),courtyards=sum(t['holes'] for t in out),max_boundary_difference_m=max(t['max_boundary_difference_m'] for t in out),records=out)
(root/'docs/verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print('GLB 2.0 / mesh 元数据匹配',len(doc['meshes']))
print('校验建筑基底',len(out),'内院',result['courtyards'])
print('三角面回读 vs. 投影后 GIS 图形')
print('最大边界 Hausdorff 距离 = %.8f m'%result['max_boundary_difference_m'])
print('通过。数值误差仅对应格式转换，不代表实地精度。')

# Check the additional roof skins separately from ground geometry. The numerical
# comparison confirms the conversion only, not the accuracy of the source survey.
measurements=[]
for mesh in doc['meshes']:
    rec=meta['meshes'][mesh['name']]
    if rec['kind']!='dome':continue
    parent=meta['meshes'][rec['parent_mesh']]
    assert rec['source']==parent['source'] and mesh['name'] in parent['dome_nodes']
    vertices=np.vstack([xyz(p['attributes']['POSITION']) for p in mesh['primitives']])
    assert vertices[:,1].min()>0 and abs(vertices[:,1].max()-rec['roof_apex_m'])<.002
    shape2d=sh.multipoints(vertices[:,[0,2]]*[1,-1])
    assert geos[rec['source']].covers(shape2d)
    measurements.append(dict(name=mesh['name'],source=rec['source'],apex_m=rec['roof_apex_m'],over_parent=True))
assert sum(r['source']=='relation/10691911' for r in measurements)==5
assert sum(r['source']=='way/770814066' for r in measurements)==1
assert len(measurements)==6
result['dome_nodes']=measurements
assert len(out)==53 and result['courtyards']==2
extra=[r for r in meta['meshes'].values() if r['kind'] in ('gate','exit','reference')]
assert len(extra)==3 and all(r['source'] not in geos for r in extra)
anchor=geos['way/612460513'].boundary.intersection(geos['way/965288627'])
assert np.linalg.norm(np.array([anchor.x,-anchor.y])-next(r['center'] for r in extra if r['kind']=='gate'))<.001
other=geos['way/612460513'].boundary.intersection(geos['way/612460516'])
assert np.linalg.norm(np.array([other.x,-other.y])-next(r['center'] for r in extra if r['kind']=='exit'))<.001
assert anchor.distance(other)>300
for i,n in [(770814728,2),(770814729,1)]:
    m=next(r for r in meta['meshes'].values() if r.get('osm_id')==i)
    assert len(m['side_entries']['doors'])==n
    assert all(sh.Point(x,-z).distance(geos['way/757270186'])<24 for x,z in m['side_entries']['doors'])
result['non_GIS']=[r['mesh_name'] for r in extra]
(root/'docs/verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print('6 处穹顶网格均与建筑元数据配对，全部顶点投影在所属建筑范围内。')

# Test the displayed geometry rather than just the GIS used to place it.
def mesh_vertices(graph,buffer,name,offset):
    m=next(a for a in graph['meshes'] if a['name']==name)
    def attr(p):
        a=graph['accessors'][p['attributes']['POSITION']]
        b=graph['bufferViews'][a['bufferView']]
        return np.frombuffer(buffer,dtype='<f4',count=a['count']*3,offset=offset+b['byteOffset']).reshape(-1,3)
    return np.concatenate([attr(p) for p in m['primitives']]).astype('f8')
verts={m['name']:mesh_vertices(doc,raw,m['name'],N+28) for m in doc['meshes']}
assert all(np.isfinite(v).all() for v in verts.values())
for name,info in meta['meshes'].items():
    if info['kind'] in ('gate','exit','building','dome','reference'):
        expected=info.get('body_apex_m',info['roof_apex_m'])
        assert abs(verts[name][:,1].max()-expected)<.003,name
def surface_at(name,y):
    v=verts[name].reshape((-1,3,3))
    t=v[np.all(np.abs(v[:,:,1]-y)<.0001,axis=1)]
    assert len(t), name
    p=sh.polygons(t[:,:,[0,2]]*[1,-1])
    return sh.union_all(p[sh.area(p)>1.e-8])
# The standalone reference shares both origin and geometry with the campus.
aux=(root/'assets/zhishan_reference.glb').read_bytes()
n=struct.unpack_from('<I',aux,12)[0]
auxdoc=json.loads(aux[20:20+n])
assert len(auxdoc['meshes'])==1
assert np.array_equal(verts['ref_zhishan'],mesh_vertices(auxdoc,aux,'ref_zhishan',n+28))
assert len(plots)==len(out)
assert not any(a.intersection(b).area>.001 for i,a in enumerate(plots) for b in plots[i+1:])
buildings=sh.union_all(plots)
reference=surface_at('ref_zhishan',.145).union(surface_at('ref_zhishan',.14))
assert not buildings.intersects(reference)
water={k:surface_at(k,.13) for k in verts if k.startswith('water_')}
pond=surface_at('farm_spray',.27)
assert geos['way/770814070'].contains(pond)
assert pond.disjoint(buildings)
assert not surface_at('green_770814070',.25).intersects(pond)
assert meta['meshes']['bldg_10691911_忠孝大楼']['west_entry']['center'][0]<0
result['farm_pool_inside_farm']=True
wet=sh.union_all(list(water.values())+[pond])
road=surface_at('road_network',.093)
pitches=sh.union_all([geos[m['source']] for m in meta['meshes'].values() if m['kind']=='sports' and geos[m['source']].area]+[surface_at('sports_770814099',.202).convex_hull])
overlap={k:float(road.intersection(other).area) for k,other in [('sports',pitches),('water',wet),('buildings',buildings),('reference',reference)]}
assert max(overlap.values())<.01,overlap
bridges={'road_849768170':'water_849768169','road_1058575524':'water_218595307','road_757270185':'water_218595307','road_1058575526':'water_972874849'}
for name,stream in bridges.items():
    footprint=sh.multipoints(verts[name][:,[0,2]]*[1,-1]).convex_hull
    assert footprint.intersection(water[stream]).area>1,name
mask=sh.union_all([buildings,wet,pitches,reference,road,geos['way/770814070']])
sh.prepare(mask)
placement={}
for node in doc['nodes']:
    if 'extensions' not in node:continue
    name=node['name']
    ps=xyz(node['extensions']['EXT_mesh_gpu_instancing']['attributes']['TRANSLATION']).astype('f8')
    pts=sh.points(ps[:,[0,2]]*[1,-1])
    assert sh.covers(geos['way/612460513'],pts).all()
    assert not sh.intersects(mask,pts).any(),name
    placement[name]=len(pts)
    if name=='streetlights':
        assert verts[name][:,1].min()==0
        assert np.all(np.linalg.norm(ps[:,None,:]-ps[None,:,:],axis=2)+10*np.eye(len(ps))>1.99)
        assert len(ps)==meta['lights']
assert sum(c for k,c in placement.items() if k.startswith('trees_'))==meta['trees']
result['site_checks']=dict(meshes=len(verts),reference_vertices_match=True,
   bridge_water_pairs=bridges,road_overlap_m2=overlap,road_overlap_tolerance_m2=.01,instances_checked=placement,
   notes='比较车道路面与实体面。桥面单列。树木、绿篱及路灯按落地点检查，不检查树冠。')
(root/'docs/verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print('核对路面交叠、4 处过水桥、独立模型顶点、建筑高度及各类落地点',sum(placement.values()),'处。')
