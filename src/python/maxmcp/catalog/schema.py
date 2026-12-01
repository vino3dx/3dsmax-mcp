"""Compact DSL for declaring MCP tool schemas.

Every tool carries a Chinese and an English description; parameter descriptions
are stored bilingually and rendered inline (``中文 | English``) so that a model
prompted in either language can still resolve the argument correctly.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .. import i18n
from . import domains as _domains


@dataclass
class Tool:
    name: str
    category: str
    description_zh: str
    description_en: str
    schema: Dict[str, Any] = field(default_factory=dict)
    bridge: Optional[str] = None
    #: when True the bridge call is flagged as destructive/mutating
    mutating: bool = True
    #: optional preset merged into the arguments before the call
    preset: Dict[str, Any] = field(default_factory=dict)
    #: handled entirely in Python (composes other tools); no MAXScript command
    local: bool = False
    #: context domains this tool invalidates; ``()`` means "nothing the scene
    #: snapshot describes".  Declared in :mod:`maxmcp.catalog.domains`, never
    #: inferred from ``mutating`` or from the bridge's undo flag.  ``None``
    #: means undeclared, which the contract test treats as a build failure.
    mutates: Optional[Tuple[str, ...]] = None

    @property
    def bridge_method(self) -> str:
        return self.bridge or self.name

    def to_mcp(self, language: str, bilingual: bool = True) -> Dict[str, Any]:
        description = i18n.render_description(self, language, bilingual)
        # i18n.render_description reads attributes via getattr on zh/en pairs
        return {
            "name": self.name,
            "description": description,
            "inputSchema": self.schema,
        }


# --------------------------------------------------------------- property DSL
def _prop(type_name: str, zh: str, en: str, **extra: Any) -> Dict[str, Any]:
    desc = i18n.render_param_description(zh, en)
    prop: Dict[str, Any] = {"type": type_name}
    if desc:
        prop["description"] = desc
    for key, value in extra.items():
        if value is not None:
            prop[key] = value
    return prop


def s(zh: str, en: str, default: Any = None, enum: Optional[Sequence[str]] = None,
      examples: Optional[Sequence[str]] = None) -> Dict[str, Any]:
    return _prop("string", zh, en, default=default, enum=list(enum) if enum else None,
                 examples=list(examples) if examples else None)


def n(zh: str, en: str, default: Any = None, minimum: Optional[float] = None,
      maximum: Optional[float] = None) -> Dict[str, Any]:
    return _prop("number", zh, en, default=default, minimum=minimum, maximum=maximum)


def i(zh: str, en: str, default: Any = None, minimum: Optional[float] = None,
      maximum: Optional[float] = None) -> Dict[str, Any]:
    return _prop("integer", zh, en, default=default, minimum=minimum, maximum=maximum)


def b(zh: str, en: str, default: Any = None) -> Dict[str, Any]:
    return _prop("boolean", zh, en, default=default)


def arr(zh: str, en: str, items: str = "string", default: Any = None) -> Dict[str, Any]:
    return _prop("array", zh, en, items={"type": items}, default=default)


def num3(zh: str, en: str, default: Any = None) -> Dict[str, Any]:
    return _prop("array", zh, en, items={"type": "number"}, minItems=3, maxItems=3, default=default)


def obj_schema(name: str = "object", desc_zh: str = "", desc_en: str = "",
               additional: bool = True) -> Dict[str, Any]:
    """A free-form name -> value object; the caller decides the keys.

    ``additional`` has to stay True for map-like parameters.  ``mod_add`` and
    ``mod_set_params`` take an object whose property names are whatever the
    modifier exposes, so a closed schema would let a client-side validator drop
    every entry before the request is ever sent.
    """
    return _prop("object", desc_zh, desc_en, additionalProperties=additional)


def any_scalar(zh: str, en: str,
               types: Sequence[str] = ("integer", "number", "string", "boolean"),
               examples: Optional[Sequence[Any]] = None) -> Dict[str, Any]:
    """One JSON scalar whose original type must survive the trip to MAXScript.

    Declaring such a parameter as ``string`` (which is what ``mod_set_param``'s
    ``value`` used to be) makes the server stringify every argument: the handler
    then receives ``"3"`` for the number 3 and a typed MAXScript property refuses
    it.  A union of scalar types is valid JSON Schema, says exactly what is
    accepted, and leaves the value alone.
    """
    return _prop(list(types), zh, en, examples=list(examples) if examples else None)


def tool(
    name: str,
    category: str,
    zh: str,
    en: str,
    props: Optional[Dict[str, Any]] = None,
    required: Optional[Sequence[str]] = None,
    bridge: Optional[str] = None,
    mutating: bool = True,
    preset: Optional[Dict[str, Any]] = None,
    local: bool = False,
    mutates: Optional[Sequence[str]] = None,
) -> Tool:
    properties = props or {}
    schema: Dict[str, Any] = {"type": "object", "properties": properties}
    if required:
        schema["required"] = list(required)
    schema["additionalProperties"] = False
    if mutates is not None:
        declared: Optional[Tuple[str, ...]] = tuple(mutates)
    elif not mutating:
        # A read-only tool is a declaration in itself: it invalidates nothing.
        declared = ()
    else:
        # None here means "no rule matched" and the contract test fails on it.
        declared = _domains.domains_for(name)
    return Tool(
        name=name,
        category=category,
        description_zh=zh.strip(),
        description_en=en.strip(),
        schema=schema,
        bridge=bridge,
        mutating=mutating,
        preset=preset or {},
        local=local,
        mutates=declared,
    )


def hub_tool(
    name: str,
    category: str,
    zh: str,
    en: str,
    actions: Sequence[str],
    mutating: bool = True,
    mutates: Optional[Sequence[str]] = None,
) -> Tool:
    """Declare a high-capacity compound hub tool that dispatches to one of ``actions``.

    Callers pass ``action`` (required) and ``params`` (optional parameter map for
    that action, or top-level parameters directly).
    """
    action_list = list(actions)
    props: Dict[str, Any] = {
        "action": s(
            "要执行的子命令名称（help=true 且省略时列出全部子命令）。可选值见 enum 列表。",
            "Sub-command action to execute (omit with help=true to list all actions). Pick from enum.",
            enum=action_list,
            examples=action_list[:3] if action_list else None,
        ),
        "params": obj_schema(
            "params",
            "传递给该 action 子命令的参数键值对象（例如 {\"name\":\"Box001\",\"length\":10}）。",
            "Parameter key-value object forwarded to the chosen action (e.g. {\"name\":\"Box001\",\"length\":10}).",
            additional=True,
        ),
        "help": b(
            "设为 true 时不执行操作，直接返回指定 action 的完整参数 Schema（省略 action 则列出该工具全部子命令说明）。",
            "When true, do not execute; return the exact parameter schema for the given action (or list all actions if omitted).",
        ),
    }
    return tool(
        name=name,
        category=category,
        zh=zh,
        en=en,
        props=props,
        required=[],
        mutating=mutating,
        local=True,
        mutates=mutates if mutates is not None else (_domains.ALL_DOMAINS if mutating else ()),
    )
#: Categories every profile keeps: connection, scene management, object
#: handling, file IO and introspection.
BASE_CATEGORIES = ("system", "scene", "objects", "files", "context")

# The default core surface is intentionally explicit.  Category-only profiles
# still exist for backwards compatibility, while this set keeps the default
# agent context focused on the field-tested modeling loop.
CORE_TOOLS = frozenset({
    "bridge_status", "bridge_ping", "bridge_capabilities", "bridge_selftest",
    "get_max_version", "execute_maxscript",
    "context_get", "context_stats",
    "scene_info", "scene_new", "scene_save", "scene_save_as", "scene_open",
    "scene_snapshot", "workflow_run",
    "create_box", "create_sphere", "create_cylinder", "create_cone",
    "create_torus", "create_teapot", "create_plane", "create_tube",
    "create_pyramid", "create_geosphere", "create_line", "create_rectangle",
    "create_circle", "transform_object", "clone_objects", "rename_object",
    "delete_objects", "select_objects", "get_selection", "list_objects",
    "convert_to_editable_poly", "poly_get_stats", "poly_get_verts",
    "poly_get_faces", "poly_get_selection", "poly_select_faces",
    "poly_extrude_faces", "poly_bevel_faces", "poly_inset_faces",
    "poly_chamfer_edges", "poly_connect_edges", "poly_weld_vertices",
    "poly_subdivide", "mod_add", "mod_bend", "mod_turbosmooth",
    "mod_symmetry", "mat_create_standard", "mat_assign", "mat_set_diffuse",
    "mat_get", "mat_list", "light_create_omni", "light_create_spot", "uvw_map",
})

# The compact surface consolidates the 395 fine-grained operations into 24
# high-capacity compound tools (4 per source module), so MCP clients with strict
# tool-count limits (typically 20-40 tools) can access 100% of the 3ds Max
# capabilities without dropping a single command.
HUB_TOOLS = frozenset({
    "max_system", "max_scene", "max_objects", "max_modeling",
    "max_materials", "max_lighting", "max_animation", "max_rigging",
    "max_pipeline", "max_vision",
})

# Default compact surface: 10 domain hubs + 2 direct scripting tools = 12 tools
# covering 100% of all 3ds Max actions without bloating client tool lists.
COMPACT_TOOLS = HUB_TOOLS | frozenset({
    "execute_maxscript", "execute_python",
})

#: Named subsets, so a client does not have to carry all tool descriptions.
PROFILES: Dict[str, Optional[set]] = {
    "full": None,
    "compact": COMPACT_TOOLS,
    "core": CORE_TOOLS,
    "modeling": set(BASE_CATEGORIES) | {"modeling"},
    "lookdev": set(BASE_CATEGORIES) | {"shading"},
    "animation": set(BASE_CATEGORIES) | {"animation"},
    "pipeline": set(BASE_CATEGORIES) | {"pipeline"},
}


class Catalog:
    """Holds every declared tool and exposes lookup helpers."""

    def __init__(self) -> None:
        self._tools: Dict[str, Tool] = {}
        self._order: List[str] = []

    def add(self, *tools: Tool) -> None:
        for entry in tools:
            if entry.name in self._tools:
                raise ValueError("duplicate tool name: {0}".format(entry.name))
            self._tools[entry.name] = entry
            self._order.append(entry.name)

    def add_all(self, tools: Sequence[Tool]) -> None:
        self.add(*tools)

    def get(self, name: str) -> Optional[Tool]:
        return self._tools.get(name)

    def names(self) -> List[str]:
        return list(self._order)

    def __len__(self) -> int:
        return len(self._tools)

    def __iter__(self):
        for name in self._order:
            yield self._tools[name]

    def categories(self) -> Dict[str, int]:
        stats: Dict[str, int] = {}
        for entry in self:
            stats[entry.category] = stats.get(entry.category, 0) + 1
        return stats

    def to_mcp(self, language: str, bilingual: bool = True,
               profile: str = "full", disabled_categories: Sequence[str] = ()) -> List[Dict[str, Any]]:
        allowed = PROFILES.get(profile, None) if profile != "full" else None
        blocked = set(disabled_categories)
        out: List[Dict[str, Any]] = []
        for entry in self:
            if allowed is not None and entry.category not in allowed and entry.name not in allowed:
                continue
            if entry.category in blocked:
                continue
            item = entry.to_mcp(language, bilingual)
            item["annotations"] = {
                "title": entry.name,
                "readOnlyHint": not entry.mutating,
                "destructiveHint": entry.mutating,
            }
            out.append(item)
        return out

    def profile_summary(self, profile: str) -> Dict[str, int]:
        allowed = PROFILES.get(profile, None) if profile != "full" else None
        stats: Dict[str, int] = {}
        for entry in self:
            if allowed is not None and entry.category not in allowed and entry.name not in allowed:
                continue
            stats[entry.category] = stats.get(entry.category, 0) + 1
        return stats
