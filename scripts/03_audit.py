"""Audit before geometry generation. The only manual lookup is by OSM ID, never by vertex."""
from pathlib import Path
import json, re, hashlib
from collections import Counter
from shapely.geometry import shape
root=Path(__file__).resolve().parents[1]
docs=root/'docs'
get=lambda f:json.loads((root/'data'/f).read_text(encoding='utf8'))
pr=get('projection.json')
all_features=get('campus.geojson')['features']
inside=[f for f in all_features if f['properties']['scope']=='campus']
buildings=[f for f in inside if f['properties']['kind']=='building']
# Semantic names from OSM amenities and the student map. No guessed dormitory numbers.
known={
770814066:('图书馆','图书借阅与自习','library',6,'四柱门廊、白色鼓座、青灰分肋顶'),
770814067:('和平大楼','教学与办公','stone',6,'米色石材、深红坡顶'),
770814068:('体育馆','室内体育','gym',4,'玻璃幕墙、银色拱顶'),
770814071:('一二三食堂','餐饮','canteen',3,'浅色外墙、深灰屋面'),
770814073:('四五食堂','餐饮','canteen',3,'浅色外墙、深灰屋面'),
770815499:('六食堂','餐饮','canteen',3,'浅色外墙、深灰屋面'),
770814723:('校医院','校园医疗','white',3,'浅色外墙'),
10691911:('忠孝大楼','教学 · A 教','academy',5,'双院与开敞环廊、四座浅色角塔'),
770814728:('仁爱大楼','教学 · B 教','brick',6,'红砖、浅色檐线与灰色屋面'),
770814729:('信义大楼','教学 · C 教','brick',6,'红砖、浅色檐线与灰色屋面'),
849768658:('四维大楼','教学与办公','vermilion',6,'朱红墙、灰色坡屋面'),
770815500:('保卫科','校园安保','white',3,'米白墙体'),
}
known[770815501]=('教师公寓','教职工居住','white',6,'浅色外墙，细节推定')
known[770814723]=('医疗用房（待核）','校园医疗','white',3,'浅色外墙，细节推定')
def num(t):
    q=re.fullmatch(r'(\d+(?:\.\d+)?)\s*(?:m|米)?',str(t).strip())
    return float(q[1]) if q else None
rows={}
for f in buildings:
    t=f['properties'];oid=t['osm_id']; tag=t.get('name')
    dorm=t['building'] in ('dormitory','apartments') or oid in (1490150447,1490150448)
    role='学生生活' if dorm else '用途待核'
    name,fn,style,default,finish=known.get(oid,(tag or ('公寓' if dorm else '未命名建筑')+' · '+str(oid)[-4:],role,'dorm' if dorm else 'white',6 if dorm else 3,'浅灰墙与砖红窗间带' if dorm else '浅色墙面与灰色屋面'))
    if not tag and oid not in known:name='公寓（楼号待核）' if dorm else '未命名建筑'
    if 1015738898<=oid<=1015738903:default=12
    if oid in (1015738902,1015738903):
        style='dorm'
        fn='东区后排 · 用途待核'
    if 1490150447<=oid<=1490150448:default=11
    if oid in (770814071,770815499):default=2
    if oid==770814067:default=7
    source='OSM name' if tag else ('学生地图与 OSM 功能标签对照' if oid in known else '类别与编号，实名缺失')
    levels=num(t.get('building:levels'))
    h=num(t.get('height'))
    basis='height' if h else 'building:levels × 3.8 m' if levels else '[默认层高补全]'
    flags=['[推断补全]']
    if not h and not levels:flags.append('[默认层高补全]')
    height=h or (levels or default)*3.8
    g=shape(f['geometry'])
    holes=sum(len(p.interiors) for p in getattr(g,'geoms',[g]))
    rows[f['id']]=dict(osm_id=oid,osm_type=t['osm_type'],name=name,real_name=tag or (name if oid in known else None),name_source=source,
        function=fn,style=style,levels=levels or (max(1,round(h/3.8)) if h else default),height_m=round(height,3),height_source=basis,
        tags=t,flags=flags,roof_shape=t.get('roof:shape'),finish=finish,holes=holes)
    if style in ('academy','library'):
        isA=style=='academy'
        rows[f['id']].update(
            vr_url='https://vr.showtimer.cn/vrShow?objId=18&workId=30&vrId='+('364' if isA else '380'),
            historic_url='https://www.720yun.com/t/befjO7kkek7#scene_id='+('3619469' if isA else '3619468'),
            reference='docs/逐栋复原施工单.md',
            roof_observed='中央开敞环廊和四处浅色小顶' if isA else '单穹顶与灯亭、四根主柱、两翼老虎窗',
            roof_inference='[推断补全] 屋顶高度、曲率、塔位与材料颜色据全景比例估计',
            level_note='[默认层高补全] 两翼窗带按五层估算' if isA else '[默认层高补全] 主体按六层等效高度估算')
# Resolve each work order into a per-object record. Source features are read-only.
import csv
orders=[s.strip('|').split('|') for s in (docs/'逐栋复原施工单.md').read_text(encoding='utf8').splitlines() if re.match(r'^\|(?:[0-9]{2}|G[12] |Z1 )',s)]
def first_id(r):return int(r[0][:2])
standard=[r for r in orders if r[0][0].isdigit()]
assert len(rows)==46 and len(orders[-1])==9
with (docs/'逐栋复原映射表.csv').open('w',encoding='utf-8-sig',newline='') as fp:
    table=csv.writer(fp)
    table.writerow(['编号','对象','名称','依据','几何','估计层高信息','屋面','墙色','可见特征','置信度','标注'])
    for idx,(fid,entry) in enumerate(sorted(rows.items(),key=lambda it:(it[1]['osm_type']!='relation',it[1]['osm_id'])),1):
        spec=max((r for r in standard if first_id(r)<=idx),key=first_id)
        _,name,refs,plan,hgt,roof,color,detail,conf=spec
        assert abs(float(hgt.split('/')[-1])-entry['height_m'])<.01,(idx,fid,hgt,entry['height_m'])
        entry.update(catalog_id='%02d'%idx,evidence=refs,roof_finish=roof,palette=color,confidence=conf,finish=detail)
        entry['flags'].append('[素材未覆盖]' if conf=='待补' else '[按正面/侧面立面规律补全]')
        if conf=='待补':entry['style']='white'
        if entry['osm_id']==770814067:entry['function']='行政办公'
        table.writerow([entry['catalog_id'],fid,entry['name'],*spec[2:],' '.join(entry['flags'])])
    for key,spec in zip(('入口锚点','出口锚点','参考层'),orders[-3:]):table.writerow([spec[0][:2],key,*spec[1:],'[推断补全]'])
c=Counter(f['properties']['kind'] for f in inside)
ts=[f['properties'] for f in inside]
cnt=lambda k,v:sum(t.get(k)==v for t in ts)
lines=['# 成都锦城学院 · 数据完整性清单','',
'本清单由 03_audit.py 在建模之前生成。校内按面内点在校界内、线与校界存在正长度交集计数。跨界线保留完整原始坐标，渲染时裁切。','',
f"校界为 [OSM way 612460513](https://www.openstreetmap.org/way/612460513)。经纬度包围盒（西、南、东、北）为 {pr['wgs84_bbox']}。校界面积约 {pr['area_m2']:,.1f} m²。",
f"校界面积质心为东经 {pr['lon']:.9f}°，北纬 {pr['lat']:.9f}°。采用以此为中心的 WGS84 等距方位投影。",
    f"校内 {len(inside)} 项，另保留 {len(all_features)-len(inside)} 项 65 m 邻域参考。",'',
'|对象|校内数量|核验结果|','|---|---:|---|',
f"|校界|{c['boundary']}|保留完整外环|",
f"|建筑|{len(buildings)}|含 {sum(f['id'].startswith('relation') for f in buildings)} 个多边形关系，合计 {sum(x['holes'] for x in rows.values())} 个内院|",
f"|建筑构件|{c['part']}|忠孝大楼圆厅 building:part|",
f"|道路、步道中心线|{c['road']}|其中 footway {cnt('highway','footway')} 条，另有两处 pedestrian 面|",
f"|运动场|{c['sports']}|pitch {cnt('leisure','pitch')} 个，track {cnt('leisure','track')} 条|",
f"|水体与水道|{c['water']}|natural=water {cnt('natural','water')} 面，水道中心线 {sum('waterway' in t for t in ts)} 条|",
f"|人工铺装|{c['plaza']+c['parking']}|pedestrian {c['plaza']} 面、停车场 {c['parking']} 面，place=square {cnt('place','square')} 面|",
f"|绿地与农田|{c['green']}|grass {cnt('landuse','grass')} 面、wood {cnt('natural','wood')} 面、farmland {cnt('landuse','farmland')} 面|",
f"|住宅用地|{c['residential']}|仅作参考，不以用地面代替楼栋|",'',
'## 缺失项与处理','',
'未找到独立校门建筑基底、至善大楼、锦城大礼堂及部分公寓、步道和广场面。与学生导览图的差异不能用手绘坐标填补。未具名建筑保留空实名字段，界面以类别和编号定位。未确认的用地不生成建筑。广进门、严出门各自以校界路口锚定，至善大楼按授权使用独立可隐藏参考层，三者均不计入原始建筑数。','',
'道路、跑道和水道的中心线按原始坐标保留。[推断补全] 无宽度标签时只作线符号加宽，避免把渲染边缘解释为实测边界。程序树位仅示意，不增补林地边界。','',
'源属性覆盖为 '+ '，'.join(f"{k} {sum(k in f['properties'] for f in buildings)}/{len(buildings)}" for k in ('name','building:levels','height','roof:shape','building:colour'))+'。','',
'[推断补全] 所有缺少高度的建筑优先用层数乘 3.8 m。缺少层数时按用途赋予估计层数，标记 [默认层高补全]。层数为等效层数，非实测。屋顶、窗格、材料、颜色及无名要素的功能说明均需现场复核。','',
'|OSM 对象|名称或显示代号|孔洞|估计层数|采用高度 m|来源|[推断补全] 外观参考|','|---|---|---:|---:|---:|---|---|']
for oid,r in rows.items():lines.append(f"|[{oid}](https://www.openstreetmap.org/{oid})|{r['name']}|{r['holes']}|{r['levels']}|{r['height_m']:.1f}|{r['height_source']}|{r['finish']}|")
lines+=['','![正北向上校内要素](footprints.png)','','© OpenStreetMap contributors · ODbL 1.0']
docs.mkdir(exist_ok=True)
out=docs/'数据完整性清单.md'
out.write_text('\n'.join(lines),encoding='utf8')
a=dict(counts=c,entries=rows,geojson_sha256=hashlib.sha256((root/'data/campus.geojson').read_bytes()).hexdigest())
(docs/'audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2),encoding='utf8')
print('\n'.join(lines[:24]))
