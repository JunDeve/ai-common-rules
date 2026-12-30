#!/usr/bin/env python3
"""Pins what hooks/scripts/negative_feedback.py catches and what it must not.

The hook used to match only words like "틀렸어" and missed every complaint
phrased the way people actually phrase them. The lookalikes matter as much: a
hook that fires on "분기별로" or "적어줘" becomes noise. Run from anywhere:

    python scripts/test_feedback_hook.py
"""

import json
import os
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HOOK = Path(__file__).resolve().parent.parent / "hooks" / "scripts" / "negative_feedback.py"

CASES = [
    # direction: the approach is wrong
    ("아니 그거 틀렸어", {"direction"}),
    ("그렇게 하지 마", {"direction"}),
    ("요구사항을 잘못 이해했어", {"direction"}),
    ("that's wrong, redo it", {"direction"}),
    # quality: right direction, not good enough
    ("버튼 색이 별로야", {"quality"}),
    ("아 이건 별론데", {"quality"}),
    ("움직임이 어색하지 않아?", {"quality"}),
    ("마음에 안드는데", {"quality"}),
    ("메뉴가 너무 난잡해", {"quality"}),
    ("두 번 눌러야 해서 불편해", {"quality"}),
    ("the header looks off", {"quality"}),
    # amount: size, count, speed
    ("입력칸이 좁아", {"amount"}),
    ("글자가 너무 작아", {"amount"}),
    ("예시가 너무 적어", {"amount"}),
    ("고를 수 있는 게 별로 없어", {"amount"}),
    ("아이콘이 왜이렇게 커보여?", {"amount"}),
    ("the text is too small", {"amount"}),
    # defect: visibly broken
    ("오른쪽 글자가 짤려있어", {"defect"}),
    ("카드끼리 겹쳐", {"defect"}),
    ("그림자가 붕 떠있는거 같은데", {"defect"}),
    ("저장 버튼이 작동 안하던데", {"defect"}),
    # more than one at once
    ("간격이 좁고 색도 어색해, 좁아 보여", {"quality", "amount"}),
    # lookalikes that are not complaints
    ("작업 시작해줘", set()),
    ("시작다음에 뭐해?", set()),
    ("분기별로 정리해줘", set()),
    ("종류별로 나눠서 보여줘", set()),
    ("문서에 적어줘", set()),
    ("설정은 적지 말고 넘어가", set()),
    ("크기는 그대로 두고 진행해", set()),
    ("좋아 다음 진행해", set()),
    ("add a feature please", set()),
]


def run(stdin: bytes, project: str = "/tmp/demo") -> tuple[int, str]:
    r = subprocess.run(
        [sys.executable, str(HOOK)], input=stdin, capture_output=True,
        env={**os.environ, "CLAUDE_PROJECT_DIR": project},
    )
    return r.returncode, r.stdout.decode("utf-8")


def kinds(out: str) -> set[str]:
    if not out.strip():
        return set()
    text = json.loads(out)["hookSpecificOutput"]["additionalContext"]
    return {k for k in ("direction", "quality", "amount", "defect") if f"- {k.upper()}:" in text}


failed = 0


def check(label: str, ok: bool, detail: str = "") -> None:
    global failed
    failed += not ok
    print(f"  {'ok  ' if ok else 'FAIL'}  {label}" + ("" if ok else f" -- {detail}"))


for prompt, expected in CASES:
    code, out = run(json.dumps({"prompt": prompt}).encode("utf-8"))
    got = kinds(out)
    check(f"{prompt} -> {sorted(expected) or 'nothing'}", code == 0 and got == expected, f"got {sorted(got)}, exit {code}")

# Raw UTF-8 on stdin is what broke on cp949 consoles; \u escapes would hide it.
code, out = run(json.dumps({"prompt": "색이 별로야"}, ensure_ascii=False).encode("utf-8"))
check("raw UTF-8 Korean is decoded", kinds(out) == {"quality"}, out)
check("names the checklist and the project", "QA_CHECKLIST.md" in out and "/tmp/demo" in out, out)

for label, bad in (("malformed JSON", b"not json"), ("no prompt key", b"{}"), ("empty stdin", b"")):
    code, out = run(bad)
    check(f"{label} stays silent and never blocks", code == 0 and out == "", f"exit {code}: {out!r}")

print(f"\n{'all passed' if not failed else f'{failed} failed'}")
sys.exit(1 if failed else 0)
