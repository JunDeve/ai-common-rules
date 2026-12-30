#!/usr/bin/env python3
"""UserPromptSubmit hook: classify a complaint and say how to act on it.

People rarely say "that's wrong" about work that is merely not good enough.
They say it looks off, or is too cramped. Those are different complaints and
need different responses, so this sorts them into four kinds:

  direction  the approach itself is wrong         -> stop, change the approach
  quality    right direction, not good enough yet -> keep it, raise the finish
  amount     too small, few, slow, or too much    -> change the number, visibly
  defect     visibly broken (clipping, cut off)   -> reproduce, fix, re-check

Fires on every prompt, so it must fail silently and never block. Any error
here -- unreadable stdin, missing "prompt" key, whatever -- exits 0 with no
output, which is the same as "no match found." A false positive only adds a
short reminder. See CLAUDE.md FEEDBACK LOOP; cases are pinned in
scripts/test_feedback_hook.py.
"""

import json
import os
import re
import sys
from pathlib import Path

# PATTERNS.md and the bump script live in the plugin, not in whatever project
# the session is open on, so the reminder has to name them by absolute path.
ROOT = Path(__file__).resolve().parents[2].as_posix()

KINDS = {
    "direction": [
        r"틀렸",
        r"그렇게\s*하지\s*마",
        r"잘못\s*(됐|된|했|만들|이해)",
        r"그게\s*아니(라|야|고|잖)",
        r"\bthat'?s\s+wrong\b",
        r"\bthat\s+is\s+wrong\b",
        r"\bdon'?t\s+do\s+that\b",
        r"\bnot\s+correct\b",
        r"\bincorrect\b",
        r"\bnot\s+what\s+i\s+(asked|meant|wanted)\b",
    ],
    "quality": [
        # Not preceded by Hangul: "분기별로", "종류별로" mean "per quarter/kind".
        # "별로 없" is about quantity and is handled under amount.
        r"(?:(?<![가-힣])|진짜|너무|전부|둘\s?다|셋\s?다)별(로(?!\s*(없|안\s))|론)",
        r"어색",
        r"부자연",
        r"(마음|맘)에\s*(안\s*(들|드)|들지\s*않)",
        r"난잡",
        r"허접",
        r"촌스러",
        r"퀄리티가?\s*(왜|너무|떨어|낮|나빠|안\s*좋)",
        r"무서워\s*보|무섭(다|네|게\s*생)",
        r"탈락",
        r"답답",
        r"불편(해|하네|하다|한데|함)",
        r"\blooks?\s+(off|bad|weird|awkward|cheap)\b",
        r"\bdon'?t\s+like\b",
        r"\bugly\b",
    ],
    "amount": [
        r"좁(아|은|네|다|지|혀)",
        # Bare 작/적 would hit 시작, 작업, 적어줘; require "too" or an ending.
        r"너무\s*(작|적|크|커|많|짧|길|느리|느려|빠르|빨리|빨라|밝|어두|비싸|비싼|촘촘|가까|멀)",
        r"(?<![가-힣])작(아서|네|다)(?![가-힣])",
        r"왜\s*(이렇게|이리|이래)?\s*(크|커|작|좁|느리|느려)",
        r"별로\s*없",
        r"부족(해|하|한)",
        r"\btoo\s+(small|big|large|few|many|slow|fast|short|long|cramped|narrow|dark|bright)\b",
    ],
    "defect": [
        r"짤려|짤리|잘려|잘렸",
        r"겹(쳐|치는|친)",
        r"파묻",
        r"(반쯤|바닥에|몸에|안에)\s*박(혀|힌)",
        r"뚫(고|려|린)",
        r"붕\s?떠|떠\s?있(는거|는게|네|잖|어)",
        r"구멍",
        r"경계선",
        r"치우치",
        r"(작동|동작)이?\s*안\s*(하|돼|되)",
        r"(안|않)\s?되던데",
        r"\b(clipping|cut\s+off|overlapp?ing|floating)\b",
    ],
}

GUIDANCE = {
    "direction": (
        "DIRECTION: the approach itself is rejected. Stop extending it; restate "
        "what the user wants in one line, then change the approach. If the cause "
        "was a habit of yours rather than this project, also log it in "
        f"{ROOT}/PATTERNS.md and run "
        f'`python "{ROOT}/scripts/bump_pattern_hits.py" <ID>`.'
    ),
    "quality": (
        "QUALITY: the direction is right, the finish is not. Keep what was "
        "accepted; do not restart. Name the single weakest part, fix it, compare "
        "before and after yourself, then show it."
    ),
    "amount": (
        "AMOUNT: size, count, speed or brightness is off. Report the old and new "
        "number, and change it enough to notice at a glance, not by a few percent. "
        "Check neighbours that share the same value."
    ),
    "defect": (
        "DEFECT: something is visibly broken. Reproduce it, fix it, re-check from "
        "the angle where it showed, and look for the same defect in sibling items."
    ),
}


def classify(prompt: str) -> list[str]:
    return [
        kind for kind, patterns in KINDS.items()
        if any(re.search(p, prompt, re.IGNORECASE) for p in patterns)
    ]


def build_context(kinds: list[str], project: str) -> str:
    where = f" (session root: {project})" if project else ""
    return (
        "The user's message reads as feedback on earlier work "
        "(see FEEDBACK LOOP in the harness). If it is not, ignore this note.\n"
        + "\n".join(f"- {GUIDANCE[k]}" for k in kinds)
        + "\nRecord it as a checkable item in QA_CHECKLIST.md at the root of the "
        f"project it concerns{where}: create the file if missing, and if the same "
        "item is already there, append today's date to it instead of duplicating. "
        "An item with two or more dates means small tweaks are not working: switch "
        "method."
    )


def main() -> int:
    try:
        # sys.stdin decodes with the system locale encoding (cp949 on Korean
        # Windows), which mangles or drops the UTF-8 JSON Claude Code sends.
        # Read raw bytes and decode explicitly instead.
        raw = sys.stdin.buffer.read()
        data = json.loads(raw.decode("utf-8"))
        prompt = data.get("prompt", "")
        if not isinstance(prompt, str) or not prompt:
            return 0

        kinds = classify(prompt)
        if not kinds:
            return 0

        project = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or ""
        print(json.dumps({
            "hookSpecificOutput": {
                "hookEventName": "UserPromptSubmit",
                "additionalContext": build_context(kinds, str(project)),
            }
        }))
    except Exception:
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
