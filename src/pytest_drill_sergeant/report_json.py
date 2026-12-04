"""The JSON report: findings in, a stable machine-readable document out.

The document is for tools that read `drill-sergeant check --format json`. Its shape
is a contract, documented in the README under "Machine-readable output". A field is
never renamed or removed, or changes meaning, without a new `SCHEMA_VERSION`; adding
a field is allowed within a version, so a reader ignores fields it does not know.
"""

import json
from collections.abc import Sequence
from typing import Any

from pytest_drill_sergeant.findings import Finding, Level
from pytest_drill_sergeant.waivers import WaivedFinding

# The version of the document's shape, an integer that only ever grows.
SCHEMA_VERSION = 1


def _finding(finding: Finding) -> dict[str, Any]:
    return {
        "rule": finding.code,
        "name": finding.name,
        "file": finding.file.as_posix(),
        "line": finding.line,
        "test": finding.test,
        "severity": str(finding.level),
        "message": finding.found,
        "why": finding.why,
        "fix": finding.fix,
    }


def report_json(
    findings: Sequence[Finding],
    *,
    waived: Sequence[WaivedFinding] = (),
    note: str | None = None,
) -> str:
    """Render findings as the JSON report: one object, ending in a newline.

    The object holds `schema_version`; `findings`, each with `rule` (the `DS###`
    code), `name`, `file` (a posix path as given), `line`, `test` (where the finding
    is, as `Finding.test`), `severity` (`fail` or `warn`), `message` (what the check
    found), `why` and `fix`; `waived`, the silenced findings in the same shape plus
    the waiver's `reason`; `summary` with the counts `total`, `fail`, `warn`, `waived`
    and `files` (files with a finding that stands); and `note`, the line saying which
    checks were skipped and why, or `null`. Findings and waived findings keep the
    engine's order (by file, line and code), so the same input gives the same bytes.

    Args:
        findings: The findings that stand, in the engine's order.
        waived: The findings inline waivers silenced, in the engine's order.
        note: A line saying which checks were skipped and why
            (`ProductionCode.note`), or `None`.

    Returns:
        The report as indented JSON text.
    """
    document = {
        "schema_version": SCHEMA_VERSION,
        "findings": [_finding(f) for f in findings],
        "waived": [{**_finding(w.finding), "reason": w.reason} for w in waived],
        "summary": {
            "total": len(findings),
            "fail": sum(f.level is Level.FAIL for f in findings),
            "warn": sum(f.level is Level.WARN for f in findings),
            "waived": len(waived),
            "files": len({f.file for f in findings}),
        },
        "note": note,
    }
    return json.dumps(document, indent=2, ensure_ascii=False) + "\n"
