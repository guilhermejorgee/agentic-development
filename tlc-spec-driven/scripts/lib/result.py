"""Gate result helpers with standardized exit codes.

Exit codes:
  0  — gate passed
  10 — gate failed (workflow violation)
  20 — prerequisite missing (file/structure expected but absent)
  30 — configuration error (e.g., missing test runner)
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from typing import Any


EXIT_OK = 0
EXIT_FAIL = 10
EXIT_MISSING = 20
EXIT_CONFIG = 30


@dataclass
class GateResult:
    gate: str
    ok: bool
    exit_code: int = EXIT_OK
    message: str = ""
    violations: list[str] = field(default_factory=list)
    hints: list[str] = field(default_factory=list)
    data: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def passed(cls, gate: str, message: str = "OK", **data: Any) -> "GateResult":
        return cls(gate=gate, ok=True, exit_code=EXIT_OK, message=message, data=data)

    @classmethod
    def failed(
        cls,
        gate: str,
        message: str,
        violations: list[str] | None = None,
        hints: list[str] | None = None,
        exit_code: int = EXIT_FAIL,
    ) -> "GateResult":
        return cls(
            gate=gate,
            ok=False,
            exit_code=exit_code,
            message=message,
            violations=violations or [],
            hints=hints or [],
        )

    def render(self, json_output: bool = False) -> str:
        if json_output:
            return json.dumps(
                {
                    "gate": self.gate,
                    "ok": self.ok,
                    "exit_code": self.exit_code,
                    "message": self.message,
                    "violations": self.violations,
                    "hints": self.hints,
                    "data": self.data,
                },
                indent=2,
            )
        icon = "✅" if self.ok else "❌"
        lines = [f"{icon} [{self.gate}] {self.message}"]
        if self.violations:
            lines.append("")
            lines.append("Violations:")
            for v in self.violations:
                lines.append(f"  - {v}")
        if self.hints:
            lines.append("")
            lines.append("How to fix:")
            for h in self.hints:
                lines.append(f"  → {h}")
        return "\n".join(lines)

    def emit(self, json_output: bool = False) -> None:
        stream = sys.stdout if self.ok else sys.stderr
        print(self.render(json_output=json_output), file=stream)
        sys.exit(self.exit_code)
