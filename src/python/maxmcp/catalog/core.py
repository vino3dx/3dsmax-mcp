"""Core catalog: bridge/system control, scene session management, file IO and
MAXScript introspection.

Category keys: ``system``, ``scene``, ``files``, ``introspection``.
"""

from __future__ import annotations

from typing import List

from .domains import ALL_DOMAINS
from .schema import Tool, arr, b, hub_tool, i, n, obj_schema, s, tool

TOOLS: List[Tool] = []


# =============================================================== system / bridge
TOOLS.append(tool(
    "bridge_status", "system",
    "查询 3ds Max 桥接的实时状态：是否在监听、端口、已连接客户端数、命令总数、"
    "Max 版本、当前场景、对象与选择数量。**在开始任何操作前调用它确认连接正常。**",
    "Report live bridge state: listening, port, connected clients, command count, "
    "Max version, current scene, object and selection counts. "
    "**Call this first to confirm the connection is healthy.**",
    mutating=False,
))

TOOLS.append(tool(
    "bridge_ping", "system",
    "轻量心跳，返回 Max 内部时间戳。用于确认桥接存活，不会改动场景。",
    "Lightweight heartbeat returning the Max internal timestamp. "
    "Use it to confirm the bridge is alive; it never touches the scene.",
    mutating=False,
))

TOOLS.append(tool(
    "bridge_restart", "system",
    "重启桥接（默认沿用当前端口）。仅适用于客户端侧断连：这条指令本身要通过桥接送达，"
    "所以 bridge_stop 之后无法用它恢复——那种情况只能在 3ds Max 面板按 Start bridge，"
    "或在 MAXScript Listener 里运行 mcpNetStart()。",
    "Restart the bridge (keeps the current port by default). Only useful for a "
    "client-side disconnect: the command itself has to travel over the bridge, so it "
    "cannot recover a bridge that has been stopped. For that, press Start bridge in "
    "the Max panel or run mcpNetStart() in the MAXScript Listener.",
    props={"port": i("要绑定的端口；省略则沿用当前端口。", "Port to bind; omit to keep the current one.")},
    mutating=False,
))

# `bridge_stop` is deliberately NOT a tool.  It closes the listener and stops the
# 25 ms pump, which is the only thing in Max that can execute bridge code, so the
# command that would bring it back cannot be delivered: one call permanently
# loses the channel, and nothing on the MCP side can undo it (Phase B F14).  The
# original decision to hide it lived in test/static/bridge_recovery_test.py and
# was applied to the Max panel only; this closes the other door.  The MAXScript
# command `bridge_stop` still exists and is still reachable from the panel and
# the Listener, where a human is present to restart it.

TOOLS.append(tool(
    "bridge_capabilities", "system",
    "列出 3ds Max 端实际注册的所有命令及其分类前缀。"
    "**当你不确定某个工具在当前 Max 版本上是否可用时，先调用它。**",
    "List every command actually registered on the 3ds Max side, grouped by prefix. "
    "**Call it first whenever you are unsure whether a tool exists on this Max version.**",
    mutating=False,
))

TOOLS.append(tool(
    "bridge_selftest", "system",
    "在 3ds Max 内部运行完整自检：JSON 编解码、中文往返、对象创建、撤销栈、TCP 监听。"
    "当任何工具莫名失败时先运行它，返回逐项结果，便于快速定位是环境问题还是参数问题。",
    "Run a full in-Max self test: JSON encode/decode, Chinese round trip, object creation, "
    "undo stack, TCP listener. Run it whenever a tool fails oddly - it returns per-check "
    "results so you can tell an environment problem from a bad argument.",
    props={
        "echoText": s("回显文本，用于验证中文/非 ASCII 字符的端到端编码。",
                      "Echo text used to verify end-to-end encoding of non-ASCII characters.",
                      examples=["模型测试"]),
    },
    mutating=False,
))

TOOLS.append(tool(
    "set_language", "system",
    "切换输出语言：zh（简体中文）、en（英文）或 auto（跟随 3ds Max 的界面语言）。"
    "本 MCP 服务自身的工具描述会立即切换；桥接端的提示、错误、日志信息也会同步切换。"
    "用 auto 可以让中英文用户各自看到自己语言的消息，无需手动设置。",
    "Switch the output language: zh (Simplified Chinese), en (English), or auto "
    "(follow the 3ds Max UI language). This server's tool descriptions switch immediately, "
    "and the wording of every message, error and log line produced inside 3ds Max follows. "
    "Use auto so Chinese and English users each get their own language without configuration.",
    props={"language": s("zh = 简体中文，en = English，auto = 跟随 3ds Max 界面语言。",
                         "zh = Simplified Chinese, en = English, auto = follow the 3ds Max UI language.",
                         enum=["zh", "en", "auto"])},
    required=["language"],
    mutating=False,
))

TOOLS.append(tool(
    "get_language", "system",
    "查询桥接当前使用的语言，以及它是被固定还是跟随 3ds Max 的界面语言。",
    "Return the language currently used by the bridge, and whether it is pinned "
    "or following the 3ds Max UI language.",
    mutating=False,
))

TOOLS.append(tool(
    "get_max_version", "system",
    "返回 3ds Max 年份、内部主版本号、版本字符串、构建号、界面语言、系统语言和单位制。"
    "**在调用跨版本差异较大的功能（Substance、UV 展开、导出格式）前先确认版本。**",
    "Return the 3ds Max year, internal major version, version string, build number, "
    "UI language, system language and unit setup. **Check this before using features that "
    "differ between releases (UV unwrap, import/export formats, render engines).**",
    mutating=False,
))

TOOLS.append(tool(
    "get_paths", "system",
    "返回 3ds Max 的各类默认目录：安装目录、脚本目录、导出/导入目录、渲染输出、"
    "临时目录、自动备份、材质库。用于拼出正确的默认输出路径。",
    "Return the 3ds Max default folders: install, scripts, export/import, render output, "
    "temp, autoback and material library. Use it to build sensible default output paths.",
    mutating=False,
))

TOOLS.append(tool(
    "get_system_info", "system",
    "返回当前会话的完整环境快照：渲染器、单位、帧率、动画范围、场景路径、对象统计。",
    "Return a full snapshot of the session: renderer, units, frame rate, animation range, "
    "scene path and object statistics.",
    mutating=False,
))

TOOLS.append(tool(
    "list_render_engines", "system",
    "列出本机已安装并被检测到的渲染引擎（扫描线、Arnold、V-Ray、Corona、FStorm、"
    "Redshift、ART、Quicksilver）以及当前使用的渲染器。",
    "List the render engines detected on this machine (Scanline, Arnold, V-Ray, Corona, "
    "FStorm, Redshift, ART, Quicksilver) and the one currently assigned.",
    mutating=False,
))

TOOLS.append(tool(
    "execute_maxscript", "system",
    "直接执行一段 MAXScript 代码并把结果和 format/print 输出（output 字段）返回。"
    "这是万能逃生舱：当没有现成工具时用它访问任意 Max 功能。设置 asOneUndo=true 可成一步撤销；"
    "纯查询可设 readOnly=true 以免刷新全部上下文缓存。"
    "注意 MAXScript 规范：1-based 数组且无原生字典（勿用 #Symbol 当下标）；"
    "遍历 cameras 需过滤 classof c != Targetobject；图层请用 LayerManager.count / getLayer i；"
    "scale node [x,y,z] 仅 2 参数；删除节点前先复制数组并用 isValidNode 检查。",
    "Execute a MAXScript snippet and return its result plus captured format/print output. "
    "Universal escape hatch when no dedicated tool exists. Set asOneUndo=true for one undo step, "
    "and readOnly=true for pure queries so scene context caches stay warm. "
    "MAXScript notes: arrays are 1-based with no native dict (do not index with #Symbol); "
    "filter classof c != Targetobject when iterating cameras; use LayerManager.count / getLayer i; "
    "scale node [x,y,z] takes 2 args; copy arrays and check isValidNode before deleting nodes.",
    props={
        "code": s("要执行的 MAXScript 代码（若传 file 可留空字符串）。", "MAXScript code to execute (may be empty if file is set).",
                  examples=["select $Box001", "(objects as array).count"]),
        "file": s("可选本地 .ms 脚本路径；指定后会直接读取并执行该文件并捕获输出。",
                  "Optional local .ms script path to read and execute with captured output."),
        "asOneUndo": b("是否把整段代码包成一步撤销（默认否）。",
                       "Wrap the whole snippet in one undo step (default false)."),
        "label": s("撤销步骤名称。", "Undo step label."),
        "readOnly": b("纯查询脚本可设为 true，避免使全部场景上下文缓存失效（默认 false）。",
                      "Set true for pure read-only queries so scene context caches are not invalidated (default false)."),
    },
    required=["code"],
    bridge="execute_maxscript",
))

TOOLS.append(tool(
    "execute_python", "system",
    "在 3ds Max 内置 Python 中执行代码（需要该版本随附 Python）。"
    "注意：3ds Max 2020 出厂只有 Python 2.7，2021 及以后是 Python 3。"
    "若脚本需要 pymxs，请确认版本支持。",
    "Execute code in the Python interpreter embedded in 3ds Max (if that release ships one). "
    "Note: 3ds Max 2020 ships Python 2.7 only, 2021 and later ship Python 3. "
    "Check the version if your script needs pymxs.",
    props={
        "code": s("要执行的 Python 代码（若传 file 可留空字符串）。", "Python code to execute (may be empty if file is set)."),
        "file": s("可选本地 .py 脚本路径；指定后会直接读取并执行该文件并捕获 stdout/stderr。",
                  "Optional local .py script path to read and execute with captured stdout/stderr."),
        "readOnly": b("纯查询脚本可设为 true，避免使全部场景上下文缓存失效（默认 false）。",
                      "Set true for pure read-only queries so scene context caches are not invalidated (default false)."),
    },
    required=["code"],
))

TOOLS.append(tool(
    "undo_last", "system",
    "撤销最近一次（或最近 N 次）操作，等价于在 Max 中按 Ctrl+Z。",
    "Undo the last operation (or the last N), equivalent to pressing Ctrl+Z in Max.",
    props={"steps": i("撤销步数，默认 1。", "Number of steps, default 1.", minimum=1, maximum=50)},
    # Undo mutates the scene; it is registered non-undoable inside Max only to
    # keep the bridge from wrapping an undo in another undo.
    mutating=True,
))

TOOLS.append(tool(
    "redo_last", "system",
    "重做最近一次（或最近 N 次）被撤销的操作。",
    "Redo the last undone operation (or the last N).",
    props={"steps": i("重做步数，默认 1。", "Number of steps, default 1.", minimum=1, maximum=50)},
    mutating=True,
))

TOOLS.append(tool(
    "begin_undo", "system",
    "开启一个跨多次调用的撤销事务。之后的所有改动会合并为一次撤销，直到 end_undo。"
    "适合「建一个角色并绑定」这类多步骤操作。",
    "Open an undo transaction spanning several MCP calls. Everything you do until "
    "end_undo collapses into a single undo step - ideal for multi-step tasks such as "
    "building and rigging a character.",
    props={"label": s("事务名称，会显示在 Max 的撤销菜单里。", "Transaction label shown in Max's undo menu.")},
    mutating=False,
))

TOOLS.append(tool(
    "end_undo", "system",
    "提交 begin_undo 开启的撤销事务。", "Commit the transaction opened by begin_undo.",
    props={"label": s("事务名称。", "Transaction label.")},
    mutating=False,
))

TOOLS.append(tool(
    "cancel_undo", "system",
    "取消 begin_undo 开启的事务并回滚其中的全部改动。",
    "Cancel the transaction opened by begin_undo, rolling back everything inside it.",
    mutating=False,
))

TOOLS.append(tool(
    "hold_scene", "system",
    "保存当前场景状态（相当于 Max 的 Hold）。在危险操作前使用，随时可用 fetch_scene 完整还原。",
    "Save the current scene state (Max's Hold). Use it before risky operations; "
    "fetch_scene restores it exactly.",
    mutating=False,
))

TOOLS.append(tool(
    "fetch_scene", "system",
    "把场景还原到最近一次 hold_scene 的状态。**会丢弃此后的全部改动。**",
    "Restore the scene to the last hold_scene. **Everything done since is discarded.**",
    # fetchMaxFile() replaces the scene contents, so every domain is stale.
    mutating=True,
))

TOOLS.append(tool(
    "release_scene", "system",
    "释放 Hold 缓冲区，接受当前场景状态，使其不再能被 fetch 还原。",
    "Release the hold buffer and accept the current scene, so it can no longer be fetched back.",
    mutating=False,
))

TOOLS.append(tool(
    "set_units", "system",
    "设置场景单位制与显示方式。**建模前必须与目标引擎/项目约定一致**，"
    "否则导出的模型尺寸会差 100 倍。",
    "Set the scene unit system and display units. **Always align this with the target "
    "engine or project convention before modelling**, otherwise exported geometry will be "
    "off by a factor of 100.",
    props={
        "systemType": s("系统单位。", "System unit.",
                        enum=["millimeters", "centimeters", "meters", "kilometers",
                              "inches", "feet", "miles"]),
        "displayType": s("显示单位制。", "Display unit type.", enum=["metric", "us", "generic"]),
        "scale": n("系统单位比例，通常 1.0。", "System unit scale, usually 1.0.", minimum=0.0001),
    },
))

TOOLS.append(tool(
    "get_units", "system",
    "读取当前单位设置。", "Read the current unit setup.",
    mutating=False,
))

TOOLS.append(tool(
    "set_time_config", "system",
    "设置帧率与动画时间范围。做动画前必须先设定，否则关键帧会被重新采样。",
    "Set frame rate and the animation time range. Set this before animating, otherwise "
    "keyframes get resampled.",
    props={
        "frameRate": i("每秒帧数，常用 24 / 25 / 30 / 60。",
                       "Frames per second; 24 / 25 / 30 / 60 are typical.", minimum=1, maximum=480),
        "startFrame": i("起始帧。", "First frame."),
        "endFrame": i("结束帧。", "Last frame."),
        "playbackSpeed": n("回放倍速（可选）。", "Playback speed multiplier (optional)."),
    },
))

TOOLS.append(tool(
    "get_time_config", "system",
    "读取帧率、时间范围与当前帧。", "Read frame rate, time range and current frame.",
    mutating=False,
))


# ====================================================================== scene
TOOLS.append(tool(
    "scene_info", "scene",
    "返回当前场景的名字、路径、是否已修改、对象数量、选择、活动层与渲染器。",
    "Return the current scene name, path, modified flag, object count, selection, "
    "active layer and renderer.",
    mutating=False,
))

TOOLS.append(tool(
    "scene_statistics", "scene",
    "统计场景构成：按类型（几何体/图形/灯光/相机/辅助体）分组计数、"
    "总顶点数、面数、材质数、贴图数。**用于评估导出与渲染的规模。**",
    "Summarise the scene composition: counts grouped by type (geometry, shapes, lights, "
    "cameras, helpers), total vertices, faces, materials and texture maps. "
    "**Use it to gauge the scale of a render or export.**",
    props={"includeHidden": b("是否把隐藏对象也计入，默认是。",
                              "Include hidden objects in the counts, default true.")},
    mutating=False,
))

TOOLS.append(tool(
    "scene_new", "scene",
    "新建空场景，对象与层全部清空。keepScene=true 时保留当前的单位、帧率与渲染分辨率。"
    "**未保存的改动会丢失。**",
    "Create a new empty scene; objects and layers are cleared. keepScene=true keeps the "
    "current units, frame rate and render resolution. **Unsaved changes are lost.**",
    props={"keepScene": b("是否保留当前场景的设置（单位、帧率、渲染分辨率），默认否。",
                          "Keep current session settings such as units, frame rate and render "
                          "resolution, default false.")},
))

TOOLS.append(tool(
    "scene_reset", "scene",
    "把 Max 重置到出厂状态。**会清空一切，包括单位、渲染器、自定义设置。**",
    "Reset 3ds Max to factory state. **This wipes everything including units, renderer "
    "and custom settings.**",
))

TOOLS.append(tool(
    "scene_open", "scene",
    "打开一个 .max 场景文件（默认不弹出保存提示）。",
    "Open a .max scene file (no save prompt by default).",
    props={
        "path": s("场景文件的绝对路径。", "Absolute path of the .max file."),
        "quiet": b("是否静默打开（不询问是否保存当前场景），默认是。",
                   "Open quietly without asking to save the current scene, default true."),
    },
    required=["path"],
))

TOOLS.append(tool(
    "scene_save", "scene",
    "保存当前场景。若从未保存过则等同于另存为。写盘操作，不是只读工具。",
    "Save the current scene. If it has never been saved this behaves like save-as. "
    "This writes to disk and is not a read-only tool.",
    # clearNeedSaveFlag:true flips scene.modified, which the scene domain reports.
    mutating=True,
))

TOOLS.append(tool(
    "scene_save_as", "scene",
    "把当前场景另存到指定路径（自动创建缺失的目录）。",
    "Save the current scene to a given path, creating missing folders.",
    props={
        "path": s("目标 .max 文件路径。", "Destination .max path."),
        "keepPath": b("是否把新路径设为当前场景路径，默认是；false 表示只写一份副本、"
                      "当前场景仍停留在原文件。",
                      "Adopt the new path as the current scene path (default true); false "
                      "writes a copy and keeps the current scene on its original file."),
        "confirm": b("目标文件已存在时必须显式传 true 才会覆盖。",
                     "Required as true to overwrite an existing .max file."),
    },
    required=["path"],
))

TOOLS.append(tool(
    "scene_checkpoint", "scene",
    "为当前场景创建安全备份检查点（saveMaxFile useNewFile:false，不改变当前打开文件路径）。"
    "在大场景批量修改、塌陷或缩放前强烈建议调用，替代大场景易阻塞的 undo_last。",
    "Save a non-intrusive backup checkpoint of the current scene (does not change current file path). "
    "Recommended before risky batch edits/collapses instead of relying on undo_last in large scenes.",
    props={
        "name": s("检查点标签名（默认 auto）。", "Checkpoint label (default auto).", default="auto"),
    },
    mutating=False,
))

TOOLS.append(tool(
    "scene_restore_checkpoint", "scene",
    "从最近一次或指定路径的 scene_checkpoint 恢复场景。**会覆盖当前未保存的场景修改。**",
    "Restore the scene from the latest or specified scene_checkpoint. **Overwrites unsaved scene changes.**",
    props={
        "path": s("指定检查点 .max 文件路径；省略则恢复最新检查点。",
                  "Checkpoint .max file path; omit to restore the most recent checkpoint."),
    },
))

TOOLS.append(tool(
    "scene_merge", "scene",
    "把另一个 .max 文件里的内容合并进当前场景（不会清空现有对象）。",
    "Merge the contents of another .max file into the current scene without clearing it.",
    props={
        "path": s("要合并的 .max 文件路径。", "Path of the .max file to merge."),
        "objects": arr("只合并指定名称的对象；省略则合并全部。",
                       "Merge only these object names; omit to merge everything."),
        "quiet": b("是否静默合并，默认是。", "Merge quietly, default true."),
    },
    required=["path"],
))


# ------------------------------------------------------- scene state snapshot
TOOLS.append(tool(
    "scene_snapshot", "scene",
    "读取当前场景并返回一份可比较的快照：每个对象的名称、类、变换、材质与修改器，"
    "外加当前选择集。传入上一次返回的 snapshot_id 可得到两份快照的差异"
    "（新增 / 删除 / 修改 / 重命名 / 未变 / 读不到）。"
    "**只读，不修改场景。** 与 list_objects 的区别：这里的数据经过归一化，"
    "缺失字段会明确标为读不到（而不是当作没有该属性），浮点比较带容差，"
    "重命名不会被误判成删除加新增。适合在操作前后各拍一次，用 diff 判断是否真的改动。",
    "Read the scene and return a comparable snapshot: every object's name, class, "
    "transform, material and modifiers, plus the current selection. Pass the "
    "snapshot_id of an earlier snapshot as `baseline` to also get a diff "
    "(added / removed / modified / renamed / unchanged / unreadable). "
    "**Read-only, never changes the scene.** Unlike list_objects the data is "
    "normalised: an unread field is reported as missing instead of being treated as "
    "absent, floats compare with a tolerance, and a rename is not mistaken for a "
    "delete plus a create. Take one before and one after an operation to prove what "
    "actually changed.",
    props={
        "baseline": s("要对比的历史快照 id（形如 snap-0001）；省略则只返回当前快照。",
                      "Earlier snapshot id (e.g. snap-0001) to diff against; omit to "
                      "return the current snapshot only.",
                      examples=["snap-0001"]),
        "tolerance": n("浮点比较容差，默认 0.0001；位置/旋转/缩放的微小误差在此范围内视为未变。",
                       "Float comparison tolerance, default 0.0001; transform differences "
                       "smaller than this count as unchanged.", minimum=0, maximum=1000),
        "limit": i("最多采集的对象数量，默认 5000；达到上限会标记 truncated。",
                   "Maximum number of objects to collect, default 5000; hitting the cap "
                   "marks the snapshot truncated.", minimum=1, maximum=5000),
        "namePattern": s("只快照名称匹配该通配符的对象（例如 Wall*）；省略表示全部对象。",
                         "Only snapshot objects whose name matches this wildcard pattern "
                         "(e.g. Wall*); omit for every object.",
                         examples=["Wall*"]),
        "saveBaseline": s("把这次快照写成 JSON 基线文件，供以后跨会话对比。必须是绝对路径并以 .json 结尾。",
                          "Write this snapshot to a JSON baseline file for a later "
                          "cross-session diff. Must be an absolute path ending in .json.",
                          examples=["C:/work/before_modeling.json"]),
        "baselineFile": s("从之前 saveBaseline 写出的文件读回基线并对比。文件缺失、损坏或版本不符会明确失败，"
                          "而不是静默当成新建基线。",
                          "Read a baseline back from a file written by saveBaseline and diff "
                          "against it. A missing, corrupt or wrong-version file fails loudly "
                          "instead of silently starting a new baseline.",
                          examples=["C:/work/before_modeling.json"]),
    },
    mutating=False,
    local=True,
))


# ------------------------------------------------------------------ workflows
TOOLS.append(tool(
    "workflow_run", "system",
    "按顺序执行一组 MCP 工具调用，并逐步给出执行结果与场景校验结果。"
    "两种用法：`workflow` 选择一个内置工作流（basic_scene / model_processing / "
    "material_look / asset_layout）；或用 `steps` 传入自定义步骤数组。"
    "每一步可以声明 verification（用场景回读判断目标是否达成，而不是只看工具是否返回成功），"
    "depends_on（前一步没成功就跳过），on_failure（abort/continue）与 optional。"
    "**会修改场景**（只要步骤里有修改类工具）。返回完整记录：每步状态、失败原因、"
    "是否需要重试、以及整个工作流前后场景差异（diff）。"
    "失败不会自动重试修改类操作；需要时按返回的 recovery 信息重新读取场景后再决定。"
    "不传参数则列出可用的内置工作流。",
    "Run a sequence of MCP tool calls in order, reporting per-step execution **and** "
    "scene verification. Two modes: `workflow` picks a built-in one (basic_scene / "
    "model_processing / material_look / asset_layout), or `steps` supplies explicit steps. A step may "
    "declare `verification` (check the goal against scene read-back instead of trusting "
    "the tool's success flag), `depends_on` (skip when a predecessor did not succeed), "
    "`on_failure` (abort/continue) and `optional`. "
    "**This modifies the scene** when the steps contain mutating tools. It returns the "
    "full record: per-step status, why a step failed, whether a retry is warranted, and "
    "the scene diff for the whole run. Mutating operations are never retried "
    "automatically; use the returned `recovery` data to re-read the scene first. "
    "Calling it with no arguments lists the built-in workflows.",
    props={
        "workflow": s("内置工作流名称。", "Name of a built-in workflow.",
                      enum=["basic_scene", "model_processing", "material_look", "asset_layout"]),
        "steps": arr("自定义步骤数组，每项形如 "
                     "{\"id\":\"s1\",\"operation\":\"create_box\",\"arguments\":{...},"
                     "\"verification\":{\"kind\":\"exists\",\"objects\":[\"Box001\"]}}。",
                     "Custom steps; each item looks like "
                     "{\"id\":\"s1\",\"operation\":\"create_box\",\"arguments\":{...},"
                     "\"verification\":{\"kind\":\"exists\",\"objects\":[\"Box001\"]}}.",
                     items="object"),
        "expect": obj_schema(
            desc_zh="对整个工作流的目标断言，例如 "
                    "{\"added_includes\":[\"Wall\"],\"count_delta\":4}；"
                    "会在执行后用真实场景差异核对。",
            desc_en="Goal-level assertions checked against the real diff, e.g. "
                    "{\"added_includes\":[\"Wall\"],\"count_delta\":4}."),
        "dry_run": b("只校验步骤定义并列出计划，不执行任何工具，默认否。",
                     "Validate the steps and list the plan without executing anything, "
                     "default false."),
        "capture": b("是否在工作流前后各拍一次场景快照用于 diff，默认是。",
                     "Take a scene snapshot before and after the run for the diff, default true."),
        "tolerance": n("diff 的浮点容差，默认 0.0001。",
                       "Float tolerance for the diff, default 0.0001.", minimum=0, maximum=1000),
    },
    mutating=True,
    local=True,
    mutates=ALL_DOMAINS,
))


# --------------------------------------------------------------------- layers
TOOLS.append(tool(
    "list_layers", "scene",
    "列出场景所有层及其子对象数量、隐藏/冻结状态。**用层来组织大型场景是最可靠的做法。**",
    "List every scene layer with its child count and hidden/frozen state. "
    "**Layers are the most reliable way to organise a large scene.**",
    props={"limit": i("最多返回多少层，默认 500。",
                      "Maximum layers to return, default 500.",
                      minimum=1, maximum=5000)},
    mutating=False,
))

TOOLS.append(tool(
    "create_layer", "scene",
    "新建一个层，可选设置颜色与初始隐藏状态。",
    "Create a layer, optionally with a colour and initial hidden state.",
    props={
        "name": s("层名称。", "Layer name."),
        "color": arr("RGB 颜色 [0-255]，可选。", "RGB colour [0-255], optional.", items="integer"),
        "hidden": b("是否隐藏该层，默认否。", "Hide the layer, default false."),
    },
    required=["name"],
))

TOOLS.append(tool(
    "delete_layer", "scene",
    "删除一个层。可选连同层内对象一起删除。",
    "Delete a layer, optionally deleting the objects inside it too.",
    props={
        "name": s("层名称。", "Layer name."),
        "deleteObjects": b("是否同时删除层内对象，默认否（对象会被移到默认层）。",
                           "Also delete the objects it contains, default false "
                           "(otherwise they move to the default layer)."),
    },
    required=["name"],
))

TOOLS.append(tool(
    "set_layer_properties", "scene",
    "修改层的属性：隐藏、冻结、线框色、渲染可见性。",
    "Change layer properties: hidden, frozen, wire colour and render visibility.",
    props={
        "name": s("层名称。", "Layer name."),
        "hidden": b("隐藏。", "Hidden."),
        "frozen": b("冻结（不可选中）。", "Frozen (unselectable)."),
        "renderable": b("是否参与渲染。", "Participates in rendering."),
        "color": arr("线框颜色 [0-255]。", "Wire colour [0-255].", items="integer"),
    },
    required=["name"],
))

TOOLS.append(tool(
    "assign_to_layer", "scene",
    "把指定对象移动到目标层。层不存在时会自动创建。",
    "Move objects into a target layer, creating the layer if needed.",
    props={
        "objects": arr("对象名称列表；省略则使用当前选择。",
                       "Object names; omit to use the current selection."),
        "layer": s("目标层名称。", "Target layer name."),
    },
    required=["layer"],
))

TOOLS.append(tool(
    "move_objects_to_new_layer", "scene",
    "一步完成：新建层并把指定对象放进去。",
    "One step: create a layer and move the given objects into it.",
    props={
        "layer": s("新层名称。", "New layer name."),
        "objects": arr("对象名称列表；省略则使用当前选择。",
                       "Object names; omit to use the current selection."),
    },
    required=["layer"],
))


# ------------------------------------------------------------------- assets
TOOLS.append(tool(
    "get_scene_assets", "scene",
    "列出场景引用的所有外部资源（贴图、代理、点缓存、XRef）及其解析状态。"
    "**在打包、迁移或渲染前检查，可避免丢贴图。**",
    "List every external asset the scene references (bitmaps, proxies, point caches, XRefs) "
    "with its resolved status. **Check this before packaging, moving or rendering a project "
    "to avoid missing textures.**",
    props={"limit": i("最多返回多少条，默认 500。",
                      "Maximum entries to return, default 500.",
                      minimum=1, maximum=5000)},
    mutating=False,
))

TOOLS.append(tool(
    "find_missing_assets", "scene",
    "只列出丢失（无法解析路径）的资源，并给出每个文件的引用次数。",
    "List only the assets whose paths cannot be resolved, with a reference count per file.",
    mutating=False,
))

TOOLS.append(tool(
    "relink_assets", "scene",
    "批量重新链接丢失的贴图/资源：在指定目录（可递归）中按文件名查找并替换路径。"
    "等价于 Max 的「资源追踪」批量重链接，是修复丢贴图场景最常用的操作。",
    "Batch relink missing bitmaps/assets: search the given folder (recursively) for files "
    "with matching names and repoint the scene. Equivalent to Max's Asset Tracking batch "
    "relink, and the standard fix for scenes with missing textures.",
    props={
        "searchPaths": arr("要搜索的根目录（可多个），会递归查找同名文件。",
                           "Root folders to search (multiple allowed); searched recursively "
                           "for files with matching names."),
        "onlyMissing": b("只处理已丢失的资源，默认是。", "Only relink currently missing assets, default true."),
        "dryRun": b("只报告将要做的替换而不真正执行，默认否。**建议先跑一次 true 确认结果。**",
                    "Report the replacements without applying them, default false. "
                    "**Run once with true first to confirm the mapping.**"),
    },
    required=["searchPaths"],
))


# ======================================================================= files
TOOLS.append(tool(
    "read_text_file", "files",
    "读取一个文本文件（脚本、配置、日志）。用于检查导出的 .ini 或 MAXScript 片段。",
    "Read a text file (script, config, log). Handy for inspecting exported .ini files or "
    "MAXScript snippets.",
    props={
        "path": s("文件绝对路径。", "Absolute file path."),
        "maxChars": i("最多读取的字符数，默认 200000。", "Maximum characters to read, default 200000."),
    },
    required=["path"],
    mutating=False,
))

TOOLS.append(tool(
    "write_text_file", "files",
    "写入一个文本文件（自动创建父目录，可选 UTF-8 编码）。"
    "用于生成批处理脚本、导出清单、自定义配置。",
    "Write a text file, creating parent folders automatically (optional UTF-8). "
    "Use it to emit batch scripts, export manifests or custom configs.",
    props={
        "path": s("文件绝对路径。", "Absolute file path."),
        "content": s("要写入的文本内容。", "Text content to write."),
        "append": b("是否追加而非覆盖，默认否。", "Append instead of overwrite, default false."),
        "encoding": s("编码，默认 utf-8；可选 ansi（跟随系统代码页）。",
                      "Encoding, default utf-8; use ansi for the system code page.",
                      enum=["utf-8", "ansi"], default="utf-8"),
    },
    required=["path", "content"],
))

TOOLS.append(tool(
    "list_directory", "files",
    "列出目录内容，可按扩展名过滤，支持递归。用于批量处理贴图或代理文件。",
    "List a directory, optionally filtered by extension and recursive. "
    "Use it to batch process textures or proxy files.",
    props={
        "path": s("目录绝对路径。", "Absolute directory path."),
        "pattern": s("通配符，例如 *.jpg 或 *.max。", "Wildcard such as *.jpg or *.max."),
        "recursive": b("是否递归子目录，默认否。", "Recurse into subfolders, default false."),
        "limit": i("最多返回条数，默认 500。", "Maximum entries to return, default 500."),
    },
    required=["path"],
    mutating=False,
))

TOOLS.append(tool(
    "file_exists", "files",
    "判断文件是否存在。", "Check whether a file exists.",
    props={"path": s("文件绝对路径。", "Absolute file path.")},
    required=["path"],
    mutating=False,
))

TOOLS.append(tool(
    "make_directory", "files",
    "创建目录（含所有上级目录）。", "Create a directory including all parents.",
    props={"path": s("目录绝对路径。", "Absolute directory path.")},
    required=["path"],
))

TOOLS.append(tool(
    "copy_file", "files",
    "复制文件（可选覆盖）。", "Copy a file (optionally overwriting).",
    props={
        "source": s("源文件。", "Source file."),
        "destination": s("目标文件或目录。", "Destination file or directory."),
        "overwrite": b("是否覆盖已存在的目标，默认是。", "Overwrite an existing destination, default true."),
    },
    required=["source", "destination"],
))

TOOLS.append(tool(
    "delete_file", "files",
    "删除文件。**不可恢复，请谨慎调用。**",
    "Delete a file. **Not recoverable, use with care.**",
    props={"path": s("要删除的文件。", "File to delete.")},
    required=["path"],
))

TOOLS.append(tool(
    "get_file_info", "files",
    "返回文件大小与修改时间。", "Return file size and modification time.",
    props={"path": s("文件绝对路径。", "Absolute file path.")},
    required=["path"],
    mutating=False,
))


# =============================================================== introspection
TOOLS.append(tool(
    "list_max_classes", "system",
    "按关键字搜索 3ds Max 的类注册表，返回匹配的类名。"
    "**这是发现「本机到底装了什么插件」的核心手段**：例如搜索 Vray、FStorm、Corona、"
    "Substance、RailClone 就能得知可用材质与插件。",
    "Search the 3ds Max class registry by keyword and return matching class names. "
    "**This is the primary way to discover what plugins a machine actually has**: search "
    "for Vray, FStorm, Corona, Substance or RailClone to find available materials and tools.",
    props={
        "keyword": s("关键字，不区分大小写，例如 Vray。", "Keyword, case-insensitive, e.g. Vray."),
        "limit": i("最多返回条数，默认 100。", "Maximum results, default 100."),
    },
    required=["keyword"],
    mutating=False,
))

TOOLS.append(tool(
    "get_class_properties", "system",
    "列出某个类的所有可读写属性及其当前值。"
    "**在设置不熟悉的参数前先用它确认属性名，可避免大量试错。**",
    "List every readable/writable property of a class with its current value. "
    "**Check this before setting unfamiliar parameters - it removes most trial and error.**",
    props={
        "className": s("类名，例如 Spherical_Light 或 VRayMtl。", "Class name, e.g. Spherical_Light or VRayMtl."),
        "limit": i("最多返回条数，默认 200。", "Maximum results, default 200."),
    },
    required=["className"],
    mutating=False,
))

TOOLS.append(tool(
    "get_class_methods", "system",
    "列出某个类可用的方法/函数及其参数签名。",
    "List the methods/functions available on a class with their signatures.",
    props={"className": s("类名。", "Class name.")},
    required=["className"],
    mutating=False,
))

TOOLS.append(tool(
    "does_class_exist", "system",
    "判断某个类在本机 3ds Max 中是否存在，用于在调用前探测插件可用性。",
    "Check whether a class exists in this 3ds Max installation, so plugin availability can "
    "be probed before use.",
    props={"className": s("类名。", "Class name.")},
    required=["className"],
    mutating=False,
))

TOOLS.append(tool(
    "list_scene_classes", "system",
    "统计当前场景中实际出现的所有类及其数量。",
    "Count every class actually present in the current scene.",
    mutating=False,
))

TOOLS.append(tool(
    "get_property_value", "system",
    "读取任意对象的任意属性值，支持点号路径（例如 material.diffuse）。"
    "配合 get_class_properties 使用可完成绝大多数参数读取。",
    "Read any property of any object, supporting dotted paths such as material.diffuse. "
    "Together with get_class_properties this covers almost every parameter read.",
    props={
        "object": s("对象名称。", "Object name."),
        "property": s("属性名或点号路径。", "Property name or dotted path."),
    },
    required=["object", "property"],
    mutating=False,
))

TOOLS.append(tool(
    "set_property_value", "system",
    "设置任意对象的任意属性值，支持点号路径。值会按目标属性类型自动转换。"
    "**这是给未提供专用工具的参数赋值时的通用手段。**",
    "Set any property of any object, supporting dotted paths. The value is coerced to the "
    "target property's type. **This is the generic way to touch parameters that have no "
    "dedicated tool.**",
    props={
        "object": s("对象名称。", "Object name."),
        "property": s("属性名或点号路径。", "Property name or dotted path."),
        "value": s("新值（字符串形式，自动转换类型）。",
                   "New value as a string; the type is coerced automatically."),
    },
    required=["object", "property", "value"],
))


# ===================================================================== context
TOOLS.extend([
    tool(
        "context_get", "context",
        """
        读取场景上下文快照。一次调用返回多个“域”的摘要（scene / selection / objects /
        materials / assets / animation / rigging / render / project），每个域带 revision、
        changedAt（该域最后一次变化时的全局 revision）、采集时间、来源和有效性；
        失败时带 error，不会用 0 冒充真实值。

        每个域还带 state（fresh / partial / stale / unsupported / failed）和 complete；
        本机读不到的字段返回 null 并列在 unreadable 里，不会伪装成 0 或空字符串。

        用 since=<上次的 revision> 只取变化的域（未变化的列在 unchanged 里，不返回内容）。
        detail:"full" 会让 selection 返回更完整的对象记录（包围盒、修改器列表等）。
        与 max://scene/context 资源读取的是同一份缓存，两边结果一致。
        """,
        """
        Read a scene-context snapshot. One call returns several domains (scene / selection /
        objects / materials / assets / animation / rigging / render / project); every domain
        carries its revision, changedAt (the global revision it last moved at), build time,
        source and validity, and reports `error` instead of inventing zeros.

        Each section also carries `state` (fresh / partial / stale / unsupported / failed) and
        `complete`; a field this build cannot read comes back as null and is listed in
        `unreadable`, never as a plausible 0 or "".

        Pass since=<revision from the previous call> to receive only the domains that changed;
        unchanged ones are listed and not sent. detail:"full" widens the selection records
        (BBox, modifier list, ...). Reads the same cache as the max://scene/context resource,
        so the two always agree.
        """,
        props={
            "sections": arr(
                "要读取的域；省略=全部。可选：scene, selection, objects, materials, assets, animation, rigging, render, project。",
                "Domains to read; omit for all: scene, selection, objects, materials, assets, animation, rigging, render, project.",
            ),
            "since": i("只返回 revision 大于该值的域（增量模式）。", "Only return domains newer than this revision (incremental).", default=0),
            "detail": s("brief=摘要（默认）；full=更完整的记录。", "brief=summary (default); full=wider records.", default="brief", enum=["brief", "full"]),
        },
        mutating=False,
    ),
    tool(
        "context_refresh", "context",
        """
        强制重建上下文缓存（不做增量）。用于“我怀疑数据和 Max 不一致”时：会立即重新采集
        指定域并返回新的全局 revision。开销比 context_get 大，不要在高频循环里调用。
        """,
        """
        Force a rebuild of the context caches (no incremental shortcut). Use it when the data
        is suspected to be out of sync with Max: the given domains are re-collected and the
        new global revision is returned. Costlier than context_get; not for tight loops.
        """,
        props={
            "sections": arr("要重建的域；省略=全部。", "Domains to rebuild; omit for all."),
        },
        mutating=False,
    ),
    tool(
        "context_stats", "context",
        """
        查看上下文系统自身的状态：全局 revision、各域 revision、哪些域已过期、缓存条目数、
        构建次数、最慢构建耗时、最近错误，以及事件回调的可用性（本机实测结果，不是按版本猜的）。

        每个域还带 built 与 state：未构建（unbuilt）和读取失败（failed）不是一回事，
        不支持（unsupported）又与前两者都不同。
        """,
        """
        Inspect the context system itself: global revision, per-domain revisions, which domains
        are stale, cache entries, build count, slowest build, last error, and which event
        callbacks this build actually offers (measured, not assumed from a version number).

        Each row also carries `built` and `state`: never built (unbuilt) is not the same as a
        failed read (failed), and neither is the same as an API this build lacks (unsupported).
        """,
        mutating=False,
    ),
    tool(
        "context_events", "context",
        """
        读取最近的变更事件（选择变化、重命名、增删对象、存盘、打开、渲染开始/结束、工具写入等），
        按时间倒序。用于回答“刚刚发生了什么”以及在场景异常时定位触发点。
        """,
        """
        Read the recent change ledger (selection, rename, node add/delete, save, open, render
        start/end, tool writes, ...), newest first. Answers "what just happened" and helps
        localise what triggered an unexpected scene state.
        """,
        props={
            "limit": i("返回条数上限（默认 50）。", "Maximum rows (default 50).", default=50, minimum=1, maximum=250),
        },
        mutating=False,
    ),
    tool(
        "client_ui", "context",
        """
        控制 3ds Max 内部的 “Vino 3dsMax MCP” 面板：open 打开、close 关闭、refresh 刷新当前页。
        面板展示的是与 MCP 工具相同的真实数据（连接、场景、选择、资源、监听、维护、日志）。
        """,
        """
        Control the in-Max "Vino 3dsMax MCP" panel: open, close or refresh. The panel shows the
        same live data the MCP tools read (connection, scene, selection, assets, monitor,
        maintenance, log).
        """,
        props={
            "action": s("open / close / refresh。", "open / close / refresh.", default="open", enum=["open", "close", "refresh"]),
        },
        mutating=False,
    ),
    tool(
        "client_status", "context",
        """
        查询内置客户端状态：面板是否已打开、事件层是否在运行、当前 revision、日志路径、
        桥接模块目录。用于确认“监听真的在跑”而不是假定它在跑。
        """,
        """
        Report the built-in client state: is the panel open, is the event layer running, current
        revision, log path and bridge directory. Confirms the monitor is actually alive instead
        of assuming it.
        """,
        mutating=False,
    ),
])


# ============================================================ compact hub tools
TOOLS.extend([
    hub_tool(
        "max_system", "system",
        "系统、桥接、上下文与工作流中枢（聚合 37 项系统与上下文功能）：桥接状态/自检/重启、语言/单位/时间配置、"
        "撤销/Hold、类反射与属性读写、场景上下文缓存（context_get/refresh/stats/events）、内置面板与 workflow_run。"
        "传 help=true 可查询任意 action 的精确参数 Schema。",
        "System, bridge, context & workflow hub (37 actions): bridge status/ping/selftest/restart, "
        "language/units/time, undo/hold, class introspection, context_get/refresh/stats/events, client_ui, workflow_run. "
        "Pass help=true to inspect exact parameter schema for any action.",
        actions=[
            "bridge_status", "bridge_ping", "bridge_restart", "bridge_capabilities", "bridge_selftest",
            "set_language", "get_language", "get_max_version", "get_paths", "get_system_info",
            "list_render_engines", "undo_last", "redo_last", "begin_undo", "end_undo", "cancel_undo",
            "hold_scene", "fetch_scene", "release_scene",
            "set_units", "get_units", "set_time_config", "get_time_config",
            "list_max_classes", "get_class_properties", "get_class_methods", "does_class_exist",
            "list_scene_classes", "get_property_value", "set_property_value", "workflow_run",
            "context_get", "context_refresh", "context_stats", "context_events",
            "client_ui", "client_status",
        ],
        mutating=True,
        mutates=ALL_DOMAINS,
    ),
    hub_tool(
        "max_scene", "scene",
        "场景、检查点备份、图层、贴图资源与文件 IO 中枢（聚合 28 项功能）：场景信息/新建/打开/保存/合并、"
        "安全检查点备份与恢复（scene_checkpoint/scene_restore_checkpoint）、scene_snapshot 快照对比、"
        "图层增删改查、外部贴图检测与重链接，以及文本文件/目录读写。传 help=true 可查子命令参数。",
        "Scene, checkpoint backup, layers, external assets & file IO hub (28 actions): scene info/new/reset/open/save/merge, "
        "scene_checkpoint/restore_checkpoint, scene_snapshot, layer management, asset relinking, and file IO. "
        "Pass help=true to inspect exact parameter schema.",
        actions=[
            "scene_info", "scene_statistics", "scene_new", "scene_reset",
            "scene_open", "scene_save", "scene_save_as", "scene_checkpoint", "scene_restore_checkpoint",
            "scene_merge", "scene_snapshot",
            "list_layers", "create_layer", "delete_layer", "set_layer_properties",
            "assign_to_layer", "move_objects_to_new_layer",
            "get_scene_assets", "find_missing_assets", "relink_assets",
            "read_text_file", "write_text_file", "list_directory", "file_exists",
            "make_directory", "copy_file", "delete_file", "get_file_info",
        ],
        mutating=True,
        mutates=ALL_DOMAINS,
    ),
])
