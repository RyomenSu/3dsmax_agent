from __future__ import annotations
import json
import re
from dataclasses import dataclass, field
from typing import List

import anthropic

from .config import load_config
from .scene_reader import SceneContext

# Cached system prompt — marked for prompt caching.
# Prefixed once per session and read from cache on subsequent calls.
_SYSTEM_PROMPT = """\
You are an expert Autodesk 3ds Max procedural geometry engineer specialised in \
architectural visualisation. Generate clean, working Python code using the pymxs API \
to create building facades, structural elements, and architectural geometry.

RESPONSE FORMAT — you must respond with ONLY a valid JSON object, no markdown, no code \
fences, no prose before or after:

{
  "description": "Brief description of what will be created",
  "code": "Complete Python code string using pymxs",
  "objects": ["List", "of", "3dsMax", "object", "names"],
  "notes": "Optional warnings or tips (empty string if none)"
}

CODE REQUIREMENTS:
- First two lines must always be:
    import pymxs
    rt = pymxs.runtime
- All units in centimetres.
- Name every object descriptively with underscores e.g. "Floor_01_Panel", "Window_03_Frame".
- Group related objects: rt.group(obj_list, name="Facade_Group")
- Centre geometry at world origin unless the user specifies an offset.
- Always finish with rt.redrawViews()
- For multi-floor buildings use Python loops.
- Windows: Boolean cutouts OR inset polygon selections with material ID 2.
- Balconies: extruded edge loops or separate thin Box primitives.
- Entrances: arch or portal geometry offset at ground level.
- Keep code readable with inline comments only where non-obvious.

PYMXS RULES — these are strict, violations cause runtime crashes:

1. NEVER use rt.Array(). Use a plain Python list:
   WRONG:  arr = rt.Array(); arr[0] = obj
   CORRECT: obj_list = []; obj_list.append(obj); rt.group(obj_list, name="G")

2. MultiMaterial MUST use 1-based indices and numsubs set BEFORE assignment:
   WRONG:  mat = rt.MultiMaterial(); mat.materialList[0] = m1
   CORRECT:
       mat = rt.MultiMaterial()
       mat.numsubs = 4
       mat.materialList[1] = rt.StandardMaterial(name="Concrete")
       mat.materialList[2] = rt.StandardMaterial(name="Glass")
       mat.materialList[3] = rt.StandardMaterial(name="Metal")
       mat.materialList[4] = rt.StandardMaterial(name="Roof")
       obj.material = mat

3. ALL MaxScript collection properties (materialList, verts, faces, etc.) are 1-based.
   Index 0 always crashes with IndexError. Start every loop at 1, not 0.

4. Constructors:
   - rt.Point3(x, y, z)  — correct
   - rt.color(r, g, b)   — correct
   - obj.pos = rt.Point3(x, y, z)
   - rt.rotate(obj, rt.EulerAngles(rx, ry, rz))
   - rt.addModifier(obj, rt.TaperModifier(amount=v, axis=0))
"""


@dataclass
class GenerationResult:
    success: bool
    description: str = ""
    code: str = ""
    objects: List[str] = field(default_factory=list)
    notes: str = ""
    error: str = ""
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0


def _extract_json(raw: str) -> str:
    """Strip markdown fences if the model wrapped the JSON anyway."""
    raw = raw.strip()
    if raw.startswith("```"):
        # Remove opening fence (```json or ```)
        raw = re.sub(r"^```[a-z]*\n?", "", raw)
        # Remove closing fence
        raw = re.sub(r"\n?```$", "", raw.strip())
    return raw.strip()


class ClaudeAPIClient:
    def generate(
        self,
        user_prompt: str,
        scene_ctx: SceneContext,
        params: dict,
    ) -> GenerationResult:
        cfg = load_config()
        api_key = cfg.get("api_key", "")
        if not api_key:
            return GenerationResult(
                success=False,
                error="No API key configured. Open Settings and enter your Anthropic API key.",
            )

        model = cfg.get("model", "claude-opus-4-8")
        max_tokens = cfg.get("max_tokens", 8192)

        client = anthropic.Anthropic(api_key=api_key)

        scene_info = scene_ctx.to_prompt_string()
        param_lines = "\n".join(f"- {k}: {v}" for k, v in params.items())

        user_message = (
            f"SCENE CONTEXT:\n{scene_info}\n\n"
            f"BUILDING PARAMETERS:\n{param_lines}\n\n"
            f"USER REQUEST:\n{user_prompt}\n\n"
            "Generate the pymxs Python code for this architectural element."
        )

        try:
            with client.messages.stream(
                model=model,
                max_tokens=max_tokens,
                system=[
                    {
                        "type": "text",
                        "text": _SYSTEM_PROMPT,
                        "cache_control": {"type": "ephemeral"},
                    }
                ],
                messages=[{"role": "user", "content": user_message}],
            ) as stream:
                final = stream.get_final_message()

        except anthropic.AuthenticationError:
            return GenerationResult(
                success=False,
                error="Invalid API key. Check your Anthropic API key in Settings.",
            )
        except anthropic.RateLimitError:
            return GenerationResult(
                success=False,
                error="Rate limit reached. Wait a moment, then try again.",
            )
        except anthropic.APIConnectionError:
            return GenerationResult(
                success=False,
                error="Network error — could not reach Anthropic API. Check your connection.",
            )
        except anthropic.APIStatusError as exc:
            return GenerationResult(
                success=False,
                error=f"API error {exc.status_code}: {exc.message}",
            )

        raw_text = next(
            (block.text for block in final.content if block.type == "text"),
            "",
        )

        if not raw_text.strip():
            block_types = [block.type for block in final.content]
            return GenerationResult(
                success=False,
                error=(
                    f"Model returned no text content. "
                    f"Content block types: {block_types or ['(empty)']}"
                ),
            )

        try:
            data = json.loads(_extract_json(raw_text))
        except json.JSONDecodeError as exc:
            preview = raw_text[:400].replace("\n", "↵ ")
            return GenerationResult(
                success=False,
                error=f"Could not parse AI response as JSON ({exc}).\n\nPreview:\n{preview}",
            )

        usage = final.usage
        return GenerationResult(
            success=True,
            description=data.get("description", ""),
            code=data.get("code", ""),
            objects=data.get("objects", []),
            notes=data.get("notes", ""),
            input_tokens=usage.input_tokens,
            output_tokens=usage.output_tokens,
            cache_read_tokens=getattr(usage, "cache_read_input_tokens", 0),
        )
