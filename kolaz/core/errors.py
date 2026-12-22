"""Structured issues and exceptions.

Every problem the tool reports is an `Issue`: a stable `code`, a JSON pointer
`path` into the scenario, a human `message`, and when possible a `hint` and a
JSON Patch style `suggested_patch` an agent can apply directly.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Iterable


@dataclass
class Issue:
    code: str
    message: str
    path: str = ""
    severity: str = "error"  # "error" | "warning"
    hint: str | None = None
    suggested_patch: dict[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        return {k: v for k, v in asdict(self).items() if v is not None}

    def __str__(self) -> str:
        where = f" at {self.path}" if self.path else ""
        hint = f"\n    hint: {self.hint}" if self.hint else ""
        return f"[{self.severity}] {self.code}{where}: {self.message}{hint}"


class KolazError(Exception):
    """Base error. Carries one or more issues and a process exit code."""

    exit_code = 4

    def __init__(self, issues: Issue | Iterable[Issue] | str, code: str = "ERROR"):
        if isinstance(issues, str):
            issues = [Issue(code=code, message=issues)]
        elif isinstance(issues, Issue):
            issues = [issues]
        self.issues: list[Issue] = list(issues)
        super().__init__("; ".join(i.message for i in self.issues) or code)

    def to_dict(self) -> dict[str, Any]:
        return {"ok": False, "errors": [i.to_dict() for i in self.issues]}


class ScenarioError(KolazError):
    """The scenario (or its referenced files) is wrong. Fix the scenario."""

    exit_code = 1


class EnvError(KolazError):
    """The machine is missing something (ffmpeg, GPU, optional package)."""

    exit_code = 3


def split(issues: Iterable[Issue]) -> tuple[list[Issue], list[Issue]]:
    errors, warnings = [], []
    for i in issues:
        (errors if i.severity == "error" else warnings).append(i)
    return errors, warnings
