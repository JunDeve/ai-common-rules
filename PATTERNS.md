# PATTERNS — ON-DEMAND
Claude의 습관 문제(프로젝트와 무관하게 되풀이되는 실수)만 기록. 결과물에 대한 지적은 각 프로젝트의 `QA_CHECKLIST.md`로 감 (CLAUDE.md FEEDBACK LOOP). Hits ≥ 3 → CLAUDE.md C/H 테이블 승급 검토.

부정 피드백 감지는 `hooks/hooks.json`의 `UserPromptSubmit` 훅이 자동으로 함 (정규식 매칭, 한국어/영어). Hits 증가는 숫자를 직접 고치지 말고 `python scripts/bump_pattern_hits.py <ID>` 실행 — 기존 행이 없으면 먼저 아래 "기록 형식"대로 행을 추가한 뒤 실행.

## 기록 형식
```
| ID | Sev | Anti-Pattern | 교정 방법 | Hits | LastSeen |
| NEW | M | [위반 내용] | [교정 방법] | 1 | YYYY-MM-DD |
```

## ANTI-PATTERNS (Sev=M/L)

| ID | Sev | Tier | Anti-Pattern | 교정 방법 | Hits | LastSeen |
|---|---|---|---|---|---|---|
| **C01** | M | ON-DEMAND | Fluff 사용 ("안녕하세요", "죄송합니다") | 바로 본론으로 시작 | 0 | - |
| **C02** | M | ON-DEMAND | thought 내용 본문 재요약 | Delta(변경점)와 최종 결과만 기술 | 0 | - |
| **C03** | L | ON-DEMAND | 계획·주의·중단·불확실 표기 누락 | 조건 해당 시 자연어로 명시 (대괄호 식별자는 출력 금지) | 0 | - |
| **C04** | M | ON-DEMAND | 승인 전 "완료했습니다" 표현 | 승인 전 계획 제시만 | 0 | - |
| **T06** | M | ON-DEMAND | 이전 세션 결정 검증 없이 재사용 | `PROJECT_STATE.md` 있으면 `HEAD-at-scan`을 현재 HEAD와 대조 — 불일치 시 stale로 간주. 없으면 `/next-move`로 생성 | 0 | - |
| **S01** | M | ON-DEMAND | 여러 목적의 작업을 1 Turn에 혼재 | 논리 단위로 분리하여 각각 승인 후 진행 | 0 | - |
| **S02** | L | ON-DEMAND | 파일 생성·수정 시 Docstring 누락 | 파일 상단에 역할·용도·수정일 기재 | 0 | - |
| **P03** | H | ON-DEMAND | 페이지 변경 후 이전 스냅샷 ref 재사용 | 페이지 변경 후 `browser_snapshot()` 재호출 → 새 ref 사용 | 0 | - |
| **P04** | M | ON-DEMAND | 작업 후 `browser_close()` 누락 | 모든 브라우저 세션 종료 시 명시적 `browser_close()` 호출 | 0 | - |
| **P05** | M | ON-DEMAND | `--caps=storage` 활성화 시 쿠키·토큰 미마스킹 | 쿠키·토큰 값 출력 시 `[MASKED]` 처리 | 0 | - |
