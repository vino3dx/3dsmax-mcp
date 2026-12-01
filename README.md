# 3dsmax-mcp

![3dsmax-mcp](https://raw.githubusercontent.com/vino3dx/3dsmax-mcp/main/src/cover.png)

Let AI agents work directly with Autodesk 3ds Max (2020–2027+) — modeling, transforms, coordinate systems, modifiers, materials, UVW tools, lighting, rendering, baking, and game engine export.

[English](README.md) · [简体中文](README.zh-CN.md)

## Overview

`3dsmax-mcp` connects an MCP-compatible AI client (Cursor, Claude Desktop, WorkBuddy, Windsurf, Cline, etc.) to a running 3ds Max instance.

- **Python MCP server** (`src/python/maxmcp/`): standalone Python 3.8+ standard-library process (no dependency on 3ds Max's embedded Python version). Supports `stdio`, Streamable HTTP (`POST /mcp`), and legacy SSE (`GET /sse`).
- **MAXScript bridge** (`src/ms/`): pure MAXScript TCP listener running on 3ds Max's main thread (`127.0.0.1:8765`), compatible with 3ds Max 2020 through 2027+.

## Quick Start

### 1. One-Click Install (Windows — installs MCP server + 3ds Max bridge + client configs)

**PowerShell:**

```powershell
irm https://raw.githubusercontent.com/vino3dx/3dsmax-mcp/main/scripts/install.ps1 | iex
```

**CMD:**

```cmd
powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://raw.githubusercontent.com/vino3dx/3dsmax-mcp/main/scripts/install.ps1 | iex"
```

**From a downloaded Release zip (`3dsmax-mcp-v*-full.zip`) or cloned repo:**

```bash
scripts\install.bat
# or: python scripts/install.py --yes
```

Restart 3ds Max so the startup loader launches the bridge, then restart your MCP client.

### 2. Verify Installation

```bash
python scripts/doctor.py
```

### 3. Manual `mcp.json` Configuration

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

## Consolidated Tool Surface (Default `compact`: 12 Tools)

By default, `3dsmax-mcp` exposes **12 compact endpoints** (10 domain hubs + 2 direct scripting tools) covering all **415 tools** across 9 categories (**373** MAXScript commands) without bloating client tool limits.

Every hub supports `help: true` to inspect exact parameter schemas on demand without calling 3ds Max:
- `max_objects(help=true)` — lists all actions in that hub
- `max_objects(action="reset_xform", help=true)` — returns the exact JSON schema for `reset_xform`

| Tool | Domain | Key Capabilities |
| --- | --- | --- |
| `max_system` | System & Context | Bridge status/selftest, units/time, undo/hold, class introspection, `context_get`/`stats`, `workflow_run` |
| `max_scene` | Scene & Files | Open/save/merge, `scene_checkpoint` / `scene_restore_checkpoint`, `scene_snapshot`, layers, assets, file IO |
| `max_objects` | Objects & Transforms | Primitives/splines, world/local/parent `transform_object`, `get_coord_sys`/`set_coord_sys`, `set_pivot` (incl. `bottom_center`/`world_align`), `reset_xform`, placement, selection, hierarchy, booleans |
| `max_modeling` | Modeling & Modifiers | Editable Poly queries/edits, modifier stack, `mod_get_gizmo_info`/`mod_set_gizmo`, `mod_copy`, `mod_collapse`, 23 modifiers, spline modeling |
| `max_materials` | Materials & UVW | Materials/PBR/libraries, maps, `uvw_map` (multi-channel/axis), `uvw_xform`, `uvw_flatten_pack`, `uvw_channel_ops`, `uvw_unwrap`/`quick_peel`/`get_channels` |
| `max_lighting` | Lights & Cameras | Lights/sun, standard & physical cameras, environment & exposure |
| `max_animation` | Animation | Keyframes, playback, controllers, wiring, constraints |
| `max_rigging` | Rigging | Bones, IK solvers, Skin weighting, Morpher |
| `max_pipeline` | Render, Bake & IO | Rendering, render elements, RTT/BTT baking, FBX/OBJ/glTF/USD/ABC/STL/3DS import/export |
| `max_vision` | Vision & Viewport | `vision_capture`/`views`/`preview` (MCP image blocks), viewport control |
| `execute_maxscript` | Direct Script | Run inline MAXScript or local `.ms` (`file`), auto-wraps top-level `local`, captures Listener `output`, supports `readOnly: true` |
| `execute_python` | Direct Script | Run inline Python or local `.py` (`file`) in Max's Python (Py 2.7 on Max 2020 & Py 3 on 2021+), captures stdout/stderr, supports `readOnly: true` |

## Full Tool Breakdown (415 tools)

| Category | Reported tools | Main areas |
| --- | --- | --- |
| `system` | 34 | Bridge, diagnostics, scripting, undo/hold, units, time, introspection |
| `scene` | 21 | Scene lifecycle, checkpoints, snapshots, layers, external assets |
| `files` | 8 | File and directory IO |
| `objects` | 69 | Primitives, splines, transforms, coordsys, Reset XForm, pivot, placement, hierarchy, booleans |
| `modeling` | 86 | Editable Poly, modifier stack, gizmo/copy, spline modeling |
| `shading` | 74 | Materials, maps, UVW toolkit, lights, cameras, environment |
| `animation` | 61 | Keyframes, controllers, constraints, rigging, skinning, Morpher |
| `pipeline` | 56 | Rendering, baking, import/export, Vision & viewport |
| `context` | 6 | Scene context cache, event ledger, in-Max panel |

Inspect profiles and tools locally:

```bash
python -m maxmcp --list-profiles
python -m maxmcp --list-tools
```

## Security & Reliability Notes

- `execute_maxscript`, `execute_python`, and file tools run with the permissions of the 3ds Max process. Only connect trusted MCP clients.
- When binding HTTP to a non-loopback host, always pass `--http-token YOUR_SECRET`.
- In large scenes, prefer `scene_checkpoint` / `scene_restore_checkpoint` before risky batch edits instead of relying on `undo_last`.

## Development & Tests

```bash
python scripts/verify.py
python test/static/ms_check.py src/ms
python scripts/test_e2e.py
```

## License

MIT. See [LICENSE](LICENSE).
