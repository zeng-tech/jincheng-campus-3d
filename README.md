# 成都锦城学院 · 三维校园

[在线漫游](https://jincheng-campus-3d.qq491716932.chatgpt.site/) · [中部宿舍](https://jincheng-campus-3d.qq491716932.chatgpt.site/#dorms) · [宿舍区步行](https://jincheng-campus-3d.qq491716932.chatgpt.site/#reswalk)

用 Three.js 探索成都锦城学院。可以从广进门出发，沿广严大道走到教学区，也可以切换至黄昏，从空中查看两座湖和沿岸楼群。

- 沙盘中有 53 栋建筑，可点选楼体查看屋面和立面。32 栋多层公寓分别建模，楼间留有可通行的小路。
- 在导览中选择 8 条漫游路线，也可以双击地面自由行走。拖动转向，WASD 或方向键移动，Shift 切换骑行，Esc 返回沙盘。
- 通过图层面板查看道路、水系与植被，叠加地物轮廓和 50 米网格，对照原始地图。

## 本地运行

下载并解压仓库，在包含 `index.html` 的目录运行以下命令。网页已带模型和 Three.js，无需安装前端依赖。

```sh
python -m http.server 8000 --bind 127.0.0.1
```

用支持 WebGL 2 和 DecompressionStream 的浏览器打开 [本地校园](http://127.0.0.1:8000/)。直接双击 HTML 会受到浏览器本地文件读取限制。开源版未打包实拍照片，沿途照片按钮已隐藏。

## 修改和重建

`src/` 包含场景加载、光照、导览和角色控制。`scripts/` 根据 `data/campus.geojson` 和投影参数生成模型。只改网页时无需重建几何。

用 Python 3.11 在虚拟环境中运行以下命令。Linux 可安装 Noto Sans CJK 字体以生成劳动教育实践基地的中文标牌。

```sh
python -m pip install -r requirements.txt
python build.py
```

脚本依次检查地物、生成 GLB、验证几何，再打包网页所用的 `assets/campus.bin` 和 `assets/campus_meta.json`。可将生成的 `assets/campus.glb` 导入 Blender。若要检查宿舍通道和全部漫游路线，可用 Node.js 22 或更高版本运行以下命令。

```sh
node tests/navigation.cjs
```

这是独立制作的校园可视化项目。编号用于索引模型。建筑高度、立面、绿化与部分道路按参考资料复原，实际通行请遵循现场指示。坐标与建模依据见[建模记录](docs/逐栋复原施工单.md)。

## 许可和署名

- 原创程序代码采用 [MIT 许可](LICENSE)。
- 地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)。仓库中的 OSM 数据及其衍生数据库按 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。发布基于这些数据生成的模型或画面时请保留地图署名。
- Three.js r170 及随附组件的许可见 [THREE-LICENSE.txt](vendor/THREE-LICENSE.txt)。
- MIT 许可只涵盖原创程序代码。校徽、校名标识、标牌图稿、模型资源及第三方全景内容不在该授权范围内。相关权利归各自权利人所有。
