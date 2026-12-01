# 3dsmax-mcp

![3dsmax-mcp](https://raw.githubusercontent.com/vino3dx/3dsmax-mcp/main/src/cover.png)

让 AI 智能体直接操控 Autodesk 3ds Max（2020–2027+）—— 覆盖建模、世界/局部坐标系变换、Reset XForm、修改器与 Gizmo、材质与完整 UVW 工具链、灯光相机、渲染烘焙与引擎资产导出。

[English](README.md) · [简体中文](README.zh-CN.md)

## 架构概览

`3dsmax-mcp` 由两部分组成：

- **Python MCP 服务端**（`src/python/maxmcp/`）：独立 Python 3.8+ 进程（仅用标准库，不依赖 Max 内置 Python 版本），支持 `stdio`、Streamable HTTP（`POST /mcp`）与 SSE（`GET /sse`）。
- **MAXScript 桥接层**（`src/ms/`）：共 10 个 MAXScript 模块（`mcp_bridge.ms` 自动加载 9 个功能模块，注册 **373** 条命令），通过本地 TCP（默认 `127.0.0.1:8765`）在 Max 主线程执行，一套脚本兼容 3ds Max 2020–2027+。

## 快速开始

### 1. 一键安装（Windows，自动安装 MCP 服务端 + 3ds Max 桥接脚本 + AI 客户端配置）

**PowerShell 一键安装：**

```powershell
irm https://raw.githubusercontent.com/vino3dx/3dsmax-mcp/main/scripts/install.ps1 | iex
```

**CMD 一键安装：**

```cmd
powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://raw.githubusercontent.com/vino3dx/3dsmax-mcp/main/scripts/install.ps1 | iex"
```

**离线压缩包（下载 Release 中的 `3dsmax-mcp-v*-full.zip` 解压）或本地源码安装：**

```cmd
scripts\install.bat
```

安装完成后重启 3ds Max（Listener 会打印桥接就绪横幅，显示 `Commands : 373`），再重启你的 AI 客户端即可。

### 2. 环境体检

```bash
python scripts/doctor.py
```

正常输出示例：`415 tools (animation=61, context=6, files=8, modeling=86, objects=69, pipeline=56, scene=21, shading=74, system=34)`，`handlers=373`。

### 3. 手动配置 `mcp.json`

```json
{
  "mcpServers": {
    "3dsmax-mcp": {
      "command": "python",
      "args": ["-m", "maxmcp", "--port", "8765", "--language", "auto", "--profile", "compact"]
    }
  }
}
```

## 精简工具面板（默认 `compact`：12 个聚合入口）

默认档位将全部 **415 个工具**（分 9 类）整合为 **12 个聚合入口**（10 个领域中枢 + 2 个脚本直通工具），既避免挤占 AI 上下文，又 100% 保留底层全部命令。

每个中枢工具均支持 `help=true` 参数自查（不触发 3ds Max 调用）：
- `max_objects(help=true)`：列出该工具下全部子命令及简介
- `max_objects(action="reset_xform", help=true)`：返回 `reset_xform` 的完整参数 Schema

| 工具名 | 领域 | 核心能力 |
| --- | --- | --- |
| `max_system` | 系统与上下文 | 桥接状态/自检、单位与帧率、撤销/Hold、类反射、`context_get`/`stats`、`workflow_run` |
| `max_scene` | 场景与文件 | 打开/保存/合并、`scene_checkpoint` 安全备份与恢复、`scene_snapshot`、图层、贴图资源、文件 IO |
| `max_objects` | 对象与变换 | 几何体/样条、世界/局部/父级 `transform_object`、`get_coord_sys`/`set_coord_sys`、`set_pivot`（含底面中心/世界对齐）、原生 `reset_xform`、落位摆放、选择、层级、布尔 |
| `max_modeling` | 建模与修改器 | Editable Poly 查询与编辑、修改器堆栈、`mod_get_gizmo_info`/`mod_set_gizmo`、`mod_copy`、`mod_collapse`、23 种修改器、样条成形 |
| `max_materials` | 材质与 UVW | 材质/PBR/材质库、贴图节点、`uvw_map`（多通道/轴向/真实尺寸）、`uvw_xform`、`uvw_flatten_pack`（支持 2 通道光照贴图）、`uvw_channel_ops`、`uvw_unwrap`/`quick_peel`/`get_channels` |
| `max_lighting` | 灯光与相机 | 各类灯光/日光、标准与物理相机、环境背景与曝光 |
| `max_animation` | 动画 | 关键帧、播放、控制器、参数连线、约束 |
| `max_rigging` | 绑定 | 骨骼链、IK 解算器、Skin 蒙皮权重、Morpher |
| `max_pipeline` | 渲染、烘焙与导出 | 渲染设置/出图/渲染元素、RTT/BTT 贴图烘焙、FBX/OBJ/glTF/USD/ABC/STL/3DS 导入导出 |
| `max_vision` | 视觉与视口 | `vision_capture`/`views`/`preview`（直接回传图片块给多模态模型）、视口控制 |
| `execute_maxscript` | 直通脚本 | 执行内联 MAXScript 或本地 `.ms` 文件（`file`），自动包裹顶层 `local`、捕获 Listener `output`、支持 `readOnly=true` |
| `execute_python` | 直通脚本 | 在 Max 内置 Python 执行内联或 `.py` 文件（兼容 Max 2020 Py2.7 与 2021+ Py3），捕获 stdout/stderr，支持 `readOnly=true` |

## 工具一览（共 415 个工具，分 9 类）

| 分类 | 数量 | 说明 |
| --- | --- | --- |
| `system` | 34 | 桥接、诊断、脚本执行、撤销/Hold、单位与时间、类反射 |
| `scene` | 21 | 场景读写、检查点备份、快照对比、图层、外部资源 |
| `files` | 8 | 文本文件与目录操作 |
| `objects` | 69 | 几何体、样条、坐标系变换、Reset XForm、轴点、摆放、选择、层级、布尔 |
| `modeling` | 86 | Editable Poly、修改器堆栈、Gizmo 控制、复制修改器、样条建模 |
| `shading` | 74 | 材质、贴图、完整 UVW 工具链、灯光、相机、环境 |
| `animation` | 61 | 关键帧、控制器、约束、骨骼、IK、蒙皮、Morpher |
| `pipeline` | 56 | 渲染、烘焙、导入导出、视觉反馈与视口 |
| `context` | 6 | 场景上下文缓存、变更账本、Max 内置面板 |

## 工具档位（Profile）

| 档位 | 工具数 | 适用场景 |
| --- | --- | --- |
| `compact` | **12** | 默认推荐：10 个领域中枢 + 2 个脚本直通工具，覆盖全部能力 |
| `core` | **60** | 精简建模高频直调子集 |
| `modeling` | **224** | 建模与修改器全量直调 |
| `lookdev` | **212** | 材质、UV、灯光、相机全量直调 |
| `animation` | **199** | 动画与绑定全量直调 |
| `pipeline` | **194** | 渲染、烘焙与导出全量直调 |
| `full` | **415** | 全部原子工具与中枢全量展开 |

## 安全与生产建议

- `execute_maxscript`、`execute_python` 与文件工具拥有 3ds Max 进程权限，请仅连接可信客户端；HTTP 监听非回环地址时必须设置 `--http-token`。
- 大场景下 `undo_last` 可能阻塞主线程，批量塌陷/清理前请优先调用 `scene_checkpoint` 做安全备份。

## 开发与校验

```bash
python scripts/verify.py
python test/static/ms_check.py src/ms
python scripts/test_e2e.py
```

## 开源协议

MIT，详见 [LICENSE](LICENSE)。
