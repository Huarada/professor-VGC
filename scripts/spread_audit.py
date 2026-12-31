"""Check the arithmetic of a spread answer against its own calculation line (ADR-154). Never imports ``src``."""

from __future__ import annotations

import re


def audit_spread(answer: str) -> list[str]:
    """What is wrong: points over the limits, a wrong total, a hit that does not survive or a speed that is not faster."""
    problems, body = [], answer.split("*How")[0]
    head = re.search(r"\*\*(?:(\d+) HP)?(?: and )?(?:(\d+) (?:Def|Sp\. Def))? points survive", body)
    speed = re.search(r"(?:\b(\d+) Spe points move|It moves) first against .+? \((\d+) against (\d+)\)", body)
    left = re.search(r"(\d+) of the 66 points are left", body)
    hit = re.search(r"does ([\d.]+)-([\d.]+)% with that spread\. Calculation: (.+)", body)
    used = [int(value or 0) for value in (*(head.groups() if head else ()), *([speed[1] or 0] if speed else []))]
    if any(value > 32 for value in used):
        problems.append(f"over 32 in one stat: {used}")
    if left is not None and sum(used) + int(left[1]) != 66:
        problems.append(f"{used} and {left[1]} left are not 66")
    if left is None and sum(used) <= 66 and used and not re.search("Not even|No spread", body):
        problems.append("points left missing")
    if speed is not None and int(speed[2]) <= int(speed[3]):
        problems.append(f"not faster: {speed[0]}")
    if hit is not None and float(hit[2]) >= 100:
        problems.append(f"does not survive: {hit[0]}")
    shown = re.search(r"\(([\d.]+) - ([\d.]+)%\)", hit[3]) if hit else None
    if hit is not None and shown is not None and any(abs(float(hit[i]) - float(shown[i])) > 0.11 for i in (1, 2)):
        problems.append(f"not the calculation: {hit[0]}")
    points = re.search(r"vs\. (\d+)[+-]? HP / (\d+)[+-]? (?:Def|SpD)", hit[3]) if hit else None
    if head is not None and points is not None and (head[1] or "0", head[2] or "0") != (points[1], points[2]):
        problems.append(f"calculated another spread: {points[0]}")
    return problems
