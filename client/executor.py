from __future__ import annotations
import io
import sys
import traceback
from dataclasses import dataclass, field
from typing import List

try:
    import pymxs  # type: ignore
    PYMXS_AVAILABLE = True
except ImportError:
    PYMXS_AVAILABLE = False


@dataclass
class ExecutionResult:
    success: bool
    output: str = ""
    error: str = ""
    objects_created: List[str] = field(default_factory=list)


class PyMXSExecutor:
    def execute(self, code: str) -> ExecutionResult:
        if not PYMXS_AVAILABLE:
            return ExecutionResult(
                success=False,
                error="pymxs is not available — plugin must run inside Autodesk 3ds Max.",
            )

        old_stdout = sys.stdout
        old_stderr = sys.stderr
        captured = io.StringIO()
        sys.stdout = captured
        sys.stderr = captured

        try:
            namespace = {"pymxs": pymxs}
            exec(compile(code, "<ai_generated>", "exec"), namespace)  # noqa: S102
            output = captured.getvalue()
            return ExecutionResult(success=True, output=output)
        except SyntaxError as exc:
            return ExecutionResult(
                success=False,
                error=f"Syntax error on line {exc.lineno}: {exc.msg}\n{exc.text or ''}",
            )
        except Exception:
            tb = traceback.format_exc()
            # Append the failing line so it's visible in the log
            import re
            m = re.search(r'line (\d+)', tb)
            if m:
                lineno = int(m.group(1)) - 1
                lines = code.splitlines()
                start, end = max(0, lineno - 1), min(len(lines), lineno + 2)
                ctx = "\n".join(
                    f"{'>>>' if i == lineno else '   '} {lines[i]}"
                    for i in range(start, end)
                )
                tb += f"\nFailing code:\n{ctx}"
            return ExecutionResult(success=False, error=tb)
        finally:
            sys.stdout = old_stdout
            sys.stderr = old_stderr
