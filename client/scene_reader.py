from __future__ import annotations
from dataclasses import dataclass, field
from typing import List

try:
    import pymxs  # type: ignore
    _rt = pymxs.runtime
    PYMXS_AVAILABLE = True
except ImportError:
    PYMXS_AVAILABLE = False


@dataclass
class ObjectInfo:
    name: str
    type: str
    position: dict = field(default_factory=lambda: {"x": 0.0, "y": 0.0, "z": 0.0})
    size: dict = field(default_factory=lambda: {"x": 0.0, "y": 0.0, "z": 0.0})


@dataclass
class SceneContext:
    selected_objects: List[ObjectInfo] = field(default_factory=list)
    scene_objects_count: int = 0
    units: str = "centimeters"

    def to_prompt_string(self) -> str:
        if not self.selected_objects:
            return (
                f"No objects selected. Scene contains {self.scene_objects_count} objects. "
                "Create new geometry from scratch at the world origin."
            )
        lines = []
        for obj in self.selected_objects:
            s = obj.size
            p = obj.position
            lines.append(
                f"- {obj.name} ({obj.type}): "
                f"{s['x']:.0f} x {s['y']:.0f} x {s['z']:.0f} cm, "
                f"pos ({p['x']:.0f}, {p['y']:.0f}, {p['z']:.0f})"
            )
        extra = (
            f" (+{len(self.selected_objects) - 1} more)"
            if len(self.selected_objects) > 1
            else ""
        )
        return f"Selected {len(self.selected_objects)} object{extra}:\n" + "\n".join(lines)


class SceneReader:
    def read(self) -> SceneContext:
        ctx = SceneContext()
        if not PYMXS_AVAILABLE:
            return ctx

        try:
            ctx.scene_objects_count = _rt.objects.count
            selection = _rt.getCurrentSelection()
            for obj in selection:
                try:
                    bbox = _rt.nodeGetBoundingBox(obj, _rt.matrix3(1))
                    size = bbox[1] - bbox[0]
                    info = ObjectInfo(
                        name=obj.name,
                        type=str(_rt.classOf(obj)),
                        position={"x": obj.pos.x, "y": obj.pos.y, "z": obj.pos.z},
                        size={
                            "x": abs(size.x),
                            "y": abs(size.y),
                            "z": abs(size.z),
                        },
                    )
                except Exception:
                    info = ObjectInfo(name=obj.name, type="Unknown")
                ctx.selected_objects.append(info)
        except Exception:
            pass

        return ctx
