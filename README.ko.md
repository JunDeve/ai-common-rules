# ai-common-rules

**Claude Code 전용.** 이 저장소는 **플러그인이자 그 자체로 마켓플레이스**입니다 — 한 번의 설치로 하네스(행동 규칙), 스킬, MCP 서버 2종, 그리고 의존성으로 묶인 업스트림 플러그인까지 전부 따라옵니다.

```bash
claude plugin marketplace add JunDeve/ai-common-rules
```
```bash
claude plugin install ai-common-rules@ai-common-rules-marketplace
```

전체 절차: [설치](#설치)

플래닝·태스크 추적은 Claude Code 내장 기능(플랜 모드, TodoWrite)에 위임합니다.

> English documentation: [README.md](README.md)

---

## 전체 구성

| 컴포넌트 | 이름 | 유형 | 역할 |
|---|---|---|---|
| **하네스** | `CLAUDE.md` | 세션 시작 시 훅이 주입하는 규칙 | 모든 세션에서 Claude의 행동 제어 — 응답 식별자, 보안 가드레일, 승인 워크플로우, 토큰 압축, 피드백 루프 |
| **스킬** | `/grill-me` | 온디맨드 슬래시 커맨드 | 코드 작성 전 플랜을 결정 트리 기반으로 한 질문씩 스트레스 테스트 |
| **스킬** | `/improve-codebase-architecture` | 온디맨드 슬래시 커맨드 | 얕은 모듈 탐지 → 리팩터 기회 제안 → 협업 설계 |
| **스킬** | `/frontend-design` | 온디맨드 슬래시 커맨드 | 코딩 전 명확한 미적 방향을 확정하고 개성 있는 프로덕션 UI 생성 |
| **스킬** | `/next-move` | 온디맨드 슬래시 커맨드 | 방치된 프로젝트의 중단 지점을 저장소 증거로 복원 → 다음 한 수 3개 제시 |
| **스킬** | `/find-app` | 수동 전용 슬래시 커맨드 | 원하는 기능이 있는 후보를 탐색 — 오픈소스 구현 먼저, 그다음 이 PC에 설치된 분석 가능한 앱, 그다음 그 기능이 있다고 알려진 다른 앱 — 고른 것을 `/reverse-port`로 넘김 |
| **스킬** | `/reverse-port` | 수동 전용 슬래시 커맨드 | 이미 가진 앱·바이너리·패키지를 [REA](https://github.com/morluto/rea)로 배포 산출물에서 분석하고, 기능 하나의 동작을 내 프로젝트로 이식 — 권한 확인 후 |
| **MCP** | Playwright | 항시 가동 브라우저 제어 | `browser_*` 툴로 웹 페이지 탐색·조작·검사를 Claude가 직접 수행 |
| **MCP** | Context7 | 항시 가동 문서 조회 | 실시간 공식 문서 fetch → 할루시네이션·deprecated API 방지 |
| **의존성** | `superpowers-developing-for-claude-code` | 자동 설치 플러그인 | 플러그인·스킬·MCP 서버 제작용 스킬 + 공식 문서 동봉 |

---

## 무엇이 달라지나

두 가지 구체적 비교 — 벤치마크 아님. 토큰 수나 "X% 감소" 같은 수치는 여기 없습니다: 진짜 신뢰할 만한 수치라면 같은 모델·같은 태스크로 여러 번 반복해야 하는데, 이 README는 뒷받침할 수 없는 숫자를 싣지 않습니다. 대신 실제로 무엇이 다른지를 그대로 서술합니다.

**일어나선 안 될 파일 읽기.** 수정하지 않은 Claude Code 세션에 `.env` 파일을 읽으라고 하면, 실제로 따를지는 그 순간 모델의 판단에 달려 있습니다. 이 플러그인을 설치하면 흔한 경우는 그렇지 않습니다 — `hooks/hooks.json`의 `PreToolUse` 훅이 `.env` 파일 읽기를 tool 호출이 실행되기도 전에 차단하고, `rm -rf`, 강제 push, hard reset도 Bash와 PowerShell 양쪽에서 마찬가지로 막습니다([보안 훅](#보안-훅) 참고). 패턴 규칙이라 의도적으로 우회하는 방법은 있고, 그 목록은 해당 섹션에 정확히 적어뒀습니다. 그래도 평범한 요청은 모델의 재량에 도달하지 못합니다.

**완료 보고가 어떻게 달라지나.** 하네스가 없으면 전형적인 완료 보고는 이런 식입니다: *"auth 모듈을 세션 방식에서 JWT 토큰 방식으로 바꿨어요! src/auth.js에 만료 검증도 추가했고, middleware/session.js의 커넥션 풀 크기도 늘렸습니다. 추가로 조정할 부분 있으면 말씀해주세요!"* — 실제 캡처한 트랜스크립트가 아니라 비정형 출력의 대표적인 예시입니다. `CLAUDE.md`의 Delta Report 형식은 같은 완료 보고가 이렇게 나오도록 강제합니다 — `CLAUDE.md`의 `GOLDEN EXAMPLES`에서 그대로 가져온 것:

```
Δ
+ src/auth.js L44: JWT 만료 시간 검증 로직 추가
~ middleware/session.js L12: pool size 10→20 변경
Risk: M / Files: 2
```

---

## 명령어 한눈에

**새 PC 설치** — 클론 후 스크립트 1개. 그게 전부.

```bash
git clone https://github.com/JunDeve/ai-common-rules && cd ai-common-rules
```
```bash
powershell -ExecutionPolicy Bypass -File install.ps1
```

Windows에서는 `install.bat`을 더블클릭해도 됩니다. macOS·Linux·Git Bash에서는 `./install.sh`.
셋 모두 `ai-common-rules`와 Superpowers를 **한 번에** 설치합니다. 끝나면 Claude Code 재시작.
상세 절차와 수동 설치: [설치](#설치)

**이 플러그인의 슬래시 커맨드**

| 커맨드 | 역할 |
|---|---|
| `/next-move` | 방치된 프로젝트의 중단 지점 복원 → 다음 한 수 3개 제시 |
| `/find-app` | 원하는 기능이 있는 앱·오픈소스를 찾고 `/reverse-port`로 안내 |
| `/reverse-port` | 이미 가진 소프트웨어를 REA로 분석 → 기능 하나를 내 프로젝트로 이식 |
| `/grill-me` | 결정 트리의 모든 가지가 해소될 때까지 계획을 한 질문씩 추궁 |
| `/improve-codebase-architecture` | 얕은 모듈 탐지 → 깊게 만드는 리팩터 제안 |
| `/frontend-design` | 의도된 미적 방향을 확정하고 UI 구현 |

**번들 의존성이 제공하는 스킬** — 직접 타이핑하지 않고 상황에 맞춰 Claude가
자동 호출합니다:

| 스킬 | 언제 개입하나 |
|---|---|
| `developing-claude-code-plugins` | 플러그인 작업 시 (이 저장소 포함) |

**설치 관리**

| 작업 | 명령 |
|---|---|
| 설치 현황 확인 | `claude plugin list` |
| 지금 바로 갱신 | `claude plugin marketplace update ai-common-rules-marketplace` |
| 제거 | `claude plugin uninstall ai-common-rules@ai-common-rules-marketplace` |
| 저장소 자체 검증 | `python scripts/validate.py` |

`autoUpdate`가 켜져 있으면 백그라운드 갱신은 알아서 돌아갑니다 — 설치 스크립트가
켜줍니다. [방치해도 최신 상태 유지하기](#방치해도-최신-상태-유지하기) 참조.

---

## 최근 변경

현재 릴리스: **v2.8.0**. 이전 이력을 포함한 전체: [CHANGELOG.md](CHANGELOG.md).

**2026-12-30**

- **완료 조건, 자체 검수, 실제 말투를 알아듣는 피드백 루프** (v2.8.0). 피드백 훅은 "틀렸어" 같은 단어만 찾아서, 긴 프로젝트의 실제 메시지 260개에 돌려보니 하나도 못 잡았습니다. 이제 지적을 방향·완성도·양·결함으로 나누고, 각각 프로젝트의 `QA_CHECKLIST.md`에 점검 항목으로 쌓습니다. "완료"에는 증거가 필요합니다.

**2026-10-19**

- **한 번 실행으로 업데이트와 Superpowers까지 처리하는 설치 스크립트** (v2.6.0, v2.7.1), **응답에 식별자를 더 이상 출력하지 않음** (v2.7.0). [CHANGELOG.md](CHANGELOG.md) 참고.
- **설치 안내 보강** (v2.5.2). 새 [동작 확인](#동작-확인) 체크리스트와 [설치로 딸려오지 않는 것](#설치로-딸려오지-않는-것)(로그인, 개인 설정, 기록, `gh auth login`, 선택 적용 deny 규칙, 로컬 클론). 설치 스크립트 문단은 실제로 확인하는 항목과 맞췄고, "v2.1.116 이상에서 검증됨"은 실제로 실행한 v2.1.204로 바꿨습니다.

**2026-10-14**

- **수정: 플러그인을 설치해도 하네스가 적용된 적이 없었습니다** (v2.5.1). Claude Code는 플러그인 루트의 `CLAUDE.md`를 로드하지 않아서, 규칙(식별자, 승인 워크플로우, 토큰 압축)은 이 저장소 자체를 연 프로젝트에서만 적용됐고 반대로 적은 README가 틀렸습니다. 이제 `SessionStart` 훅이 주입하고, `validate.py`가 연결과 크기를 검증합니다. 피드백 훅도 `PATTERNS.md`와 스크립트를 이 저장소 안에서만 통하는 상대 경로로 안내했는데, 이제 절대 경로를 씁니다. 필수 조건에 Python과 GitHub CLI도 추가했습니다.
- **`/find-app` 추가** (v2.5.0). 원하는 기능이 있는 후보를 찾는 수동 전용 스킬: 오픈소스 구현 먼저, 그다음 이 PC에 설치된 분석 가능한 앱, 그다음 그 기능이 있다고 알려진 다른 앱. 준비된 `/reverse-port` 한 줄로 끝납니다. 찾기만 하고 다운로드·설치는 하지 않습니다.
- **`/reverse-port` 추가** (v2.4.0). 이미 가진 앱·바이너리·패키지를 [REA](https://github.com/morluto/rea)로 분석하고 기능 하나의 동작을 내 프로젝트로 이식하는 수동 전용 스킬. 권한부터 확인하고 REA는 버전 고정된 일회성 `npx` 명령으로 실행하며, Claude Code에는 아무것도 등록하지 않습니다. REA를 번들하지 않고 호출하는 이유는 [관련 프로젝트](#관련-프로젝트) 참고.
- **스킬 도구 권한 수정.** `allowed-tools`는 도구를 제한하는 게 아니라 그 턴에 미리 승인합니다. `next-move`·`frontend-design`·`improve-codebase-architecture`는 더 이상 Bash/Write/Edit를 사전 승인하지 않고, `grill-me`는 `disallowed-tools`로 실제 읽기 전용이 됐습니다. `validate.py`는 이제 Bash/Write/Edit 통째 사전 승인을 거부합니다.
- **보안 훅의 무음 차단 수정.** 차단되면 예전엔 `No stderr output`만 보였는데, 이제 이유를 알려줍니다. 차단 자체는 그대로이고 여전히 의존성이 없으며 `validate.py`가 이를 강제합니다. Claude Code가 파싱하지 못하는 명령(보통 heredoc 안의 홀수 개 작은따옴표)도 차단되는데, 메시지와 [보안 훅](#보안-훅)에 우회 방법이 있습니다.
- **수정:** `/next-move`가 항상 `writing-plans`를 호출한다고 적힌 문서 — v2.3.0부터 번들되지 않습니다.
- **Windows 테스트로 찾은 보안 빈틈 3개 해결** (v2.4.2). PowerShell 툴에는 규칙이 하나도 없어서 `Get-Content .env`가 그대로 읽혔고, `.env` Read 규칙은 작업 디렉터리 안에서만 매칭됐으며, `/grill-me`는 PowerShell이 남아 있어 읽기 전용이 아니었습니다. 셋 다 막았고, README에 규칙이 여전히 막지 못하는 것을 적었으며, 확실한 차단용 `settings.json` 스니펫(선택 적용)도 넣었습니다.

**이전**

- 2026-09-27, v2.3.0 — `superpowers`를 의존성과 마켓플레이스에서 제거.
- 2026-09-14 — 보안 훅, 부정 피드백 자동화, CHANGELOG, Caveman 출처 표기, 스킬 frontmatter, 전/후 비교 섹션.

---

## 구조

```
ai-common-rules/
├── .claude-plugin/
│   ├── marketplace.json               ← 마켓플레이스 카탈로그 (이 repo + 업스트림 플러그인)
│   └── plugin.json                    ← 플러그인 매니페스트 + 의존성 + MCP 서버 (Playwright, Context7)
├── install.bat                        ← 더블클릭 설치 스크립트 (Windows) — install.ps1 래퍼
├── install.ps1                        ← 원커맨드 설치 스크립트 (Windows PowerShell)
├── install.sh                         ← 원커맨드 설치 스크립트 (macOS / Linux / Git Bash)
├── hooks/
│   ├── hooks.json                     ← PreToolUse 보안 훅 + UserPromptSubmit 피드백 훅 (자동 인식)
│   └── scripts/
│       ├── explain_block.cjs          ← 보안 훅이 호출을 막은 이유를 출력 (차단 자체는 순수 `exit 2`)
│       ├── inject_harness.cjs         ← SessionStart 훅 본체 -- CLAUDE.md를 세션 컨텍스트에 넣음
│       └── negative_feedback.py       ← UserPromptSubmit 훅 본체 -- 지적을 네 종류로 분류, 절대 차단 안 함
├── scripts/
│   ├── validate.py                    ← 구조 검증. CI와 로컬 양쪽에서 실행
│   ├── test_feedback_hook.py          ← 피드백 훅이 잡을 것과 무시할 것을 고정하는 테스트
│   └── bump_pattern_hits.py           ← PATTERNS.md 항목의 Hits 카운트를 결정론적으로 증가
├── .github/workflows/
│   └── validate.yml                   ← 모든 push·PR에서 검증 실행
├── CLAUDE.md                          ← 하네스 규칙 (SessionStart 훅이 주입)
├── PATTERNS.md                        ← M/L 안티패턴 (온디맨드, 부정 피드백 시 로드)
├── PLAYWRIGHT.md                      ← Playwright MCP 규칙 (온디맨드, 브라우저 작업 시 로드)
└── skills/
    ├── grill-me/
    │   └── SKILL.md                   ← /grill-me 슬래시 커맨드
    ├── improve-codebase-architecture/
    │   └── SKILL.md                   ← /improve-codebase-architecture 슬래시 커맨드
    ├── frontend-design/
    │   └── SKILL.md                   ← /frontend-design 슬래시 커맨드
    ├── next-move/
    │   └── SKILL.md                   ← /next-move 슬래시 커맨드
    ├── find-app/
    │   └── SKILL.md                   ← /find-app 슬래시 커맨드 (수동 전용)
    └── reverse-port/
        └── SKILL.md                   ← /reverse-port 슬래시 커맨드 (수동 전용)
```

---

## 설치

### 사전 조건

| 요구사항 | 이유 | 확인 명령 |
|---|---|---|
| Claude Code CLI | 아래 모든 명령의 실행 주체 | `claude --version` |
| Node.js + `npx` | Playwright·Context7 MCP 서버가 `npx`로 기동하고, 하네스를 주입하고 차단 이유를 알려주는 훅이 `node`로 실행되며, `/reverse-port`는 REA를 `npx`로 실행 | `npx --version` |
| Python | 부정 피드백 훅이 `python`으로 실행됨 (없으면 조용히 실패하므로 그 기능 하나만 빠짐) | `python --version` |
| GitHub CLI (로그인 상태) | `/find-app`이 `gh`로 GitHub을 검색. 선택 사항 | `gh auth status` |
| GitHub HTTPS 접근 | 마켓플레이스를 `git`으로 clone·갱신 | `git ls-remote https://github.com/JunDeve/ai-common-rules` |

Claude Code v2.1.204에서만 실행해 봤습니다. 여기서 쓰는 훅·스킬·설정(`SessionStart`, `PowerShell` 규칙, `disallowed-tools`, `disable-model-invocation`)은 시간을 두고 추가된 것들이고 최소 버전은 확인하지 않았으니, 그보다 오래된 버전은 미검증으로 보세요. 이전에 "v2.1.116 이상"이라고 적었던 건 현재 기능 세트에 대해 확인된 적이 없습니다.

### 한 번에 설치 (권장)

저장소를 클론하고 쉘에 맞는 설치 스크립트를 실행하세요. 마켓플레이스 등록 →
의존성 포함 플러그인 설치 → `obra/superpowers-marketplace` 등록 후 Superpowers
설치 → 결과 목록 출력까지 한 번에 처리합니다. 여러 번 실행해도 안전합니다.
Superpowers 설치가 실패해도 나머지는 정상 설치됩니다. `ai-common-rules`만
설치하려면 `-SkipSuperpowers`(`install.sh`는 `--skip-superpowers`)를 붙이세요.

```bash
git clone https://github.com/JunDeve/ai-common-rules && cd ai-common-rules
```

**Windows** — `install.bat` 더블클릭, 또는 `install.ps1` 우클릭 → *PowerShell로 실행*, 또는:

```bash
powershell -ExecutionPolicy Bypass -File install.ps1
```

**macOS / Linux / Git Bash**

```bash
./install.sh
```

두 스크립트 모두 시작 전에 `claude`가 PATH에 있는지 확인하고 없으면 멈춥니다.
`node`/`npx`(MCP 서버와 하네스 주입 훅), `python`(피드백 훅), `gh`(`/find-app`)가
없으면 실패시키지 않고 경고만 띄우며, 이미 등록된 마켓플레이스는 오류가 아니라
성공으로 처리합니다. 아래 수동 단계에는 없는 백그라운드 자동 갱신 설정도 켜줍니다:
[방치해도 최신 상태 유지하기](#방치해도-최신-상태-유지하기) 참조.

### 터미널 없이 클릭만

Claude 데스크탑 앱에서: **Code** 탭 → **Customize** → **개인 플러그인** →
`JunDeve/ai-common-rules`를 마켓플레이스로 추가 → `ai-common-rules` 설치.
의존성은 CLI와 동일하게 자동 해석됩니다.

> `settings.json`에 적어두는 것만으로는 **안 됩니다.** `extraKnownMarketplaces`로
> 마켓플레이스는 등록되지만, 소스가 외부 저장소인 플러그인은 여전히 설치 과정이
> 필요합니다 — 설정은 활성화만 할 뿐 내려받지 않습니다.

### 새 PC에 설치 (단계별)

**1. 이 저장소를 마켓플레이스로 등록**

```bash
claude plugin marketplace add JunDeve/ai-common-rules
```

정상 출력 마지막 줄: `✔ Successfully added marketplace: ai-common-rules-marketplace`

**2. 플러그인 설치**

```bash
claude plugin install ai-common-rules@ai-common-rules-marketplace
```

`superpowers-developing-for-claude-code`는 `plugin.json`에 `dependencies`로 선언돼 있어 **같은 단계에서 자동으로 설치·활성화**됩니다. 따로 설치하지 마세요.

**3. 검증**

```bash
claude plugin list
```

이 마켓플레이스의 플러그인 2개가 전부 `✔ enabled`여야 정상:

```
❯ ai-common-rules@ai-common-rules-marketplace                        enabled
❯ superpowers-developing-for-claude-code@ai-common-rules-marketplace enabled
```

Superpowers는 이 마켓플레이스 소속이 아닙니다. 설치 스크립트가 따로 추가하며, 수동으로는 아래처럼 합니다:

```bash
claude plugin marketplace add obra/superpowers-marketplace
```
```bash
claude plugin install superpowers@superpowers-marketplace
```

그러면 `claude plugin list`에 세 번째 항목 `superpowers@superpowers-marketplace`가 보입니다.

**4. Claude Code 재시작** (또는 `/reload-plugins`) — 하네스와 MCP 서버가 로드됩니다.

### 동작 확인

재시작 후 새 세션에서 아래를 확인하세요:

- **하네스가 적용됐는지.** 세션 시작 부분에 `SessionStart:<matcher> hook success: ai-common-rules harness, injected by the plugin's SessionStart hook…` 줄이 보입니다(재개 때 확인했고, `startup`도 비슷하게 보일 것으로 예상). 없으면 `node --version`이 되는지 확인하세요. 주입 훅은 Node가 필요하고 없으면 조용히 실패합니다.
- **스킬이 있는지.** `/`를 입력하면 `/grill-me`, `/next-move`, `/find-app`, `/reverse-port`, `/frontend-design`, `/improve-codebase-architecture`가 보입니다. `ai-common-rules:` 접두어가 붙어 보일 수도 있습니다.
- **플러그인이 활성인지.** `claude plugin list`에 각각 `✔ enabled`로 나옵니다: `@ai-common-rules-marketplace` 소속 2개, 그리고 설치 스크립트나 수동으로 추가했다면 `superpowers@superpowers-marketplace`.
- **보안 훅이 동작하는지.** 프로젝트 안의 `.env` 파일을 읽으라고 시켜보세요. 호출이 `ai-common-rules hook blocked this Read`로 거부돼야 합니다. 호출 전에 Claude가 먼저 거절하면 훅이 아니라 하네스 규칙이 동작한 것입니다.

### 설치로 딸려오지 않는 것

플러그인은 스킬, 훅, 하네스 규칙, MCP 서버 정의를 담고 있습니다. 새 PC에서는 나머지를 직접 준비해야 합니다:

- **Claude 로그인**과 내 `~/.claude/settings.json`에 있던 것(테마 등). 설치 스크립트는 마켓플레이스 항목(자동 갱신 포함)과 활성 플러그인만 추가합니다.
- **대화 기록과 저장된 메모리.** 둘 다 PC마다 따로입니다.
- **`gh auth login`.** `/find-app`은 로그인된 GitHub CLI가 필요하고, 플러그인이 대신 로그인해줄 수 없습니다.
- **선택 적용 deny 규칙.** [보안 훅](#보안-훅)의 `permissions.deny` 스니펫은 내 설정 파일에 넣는 것이라 자동으로 설치되지 않습니다.
- **개발하지 않는다면 이 저장소의 로컬 클론.** 클론은 설치 스크립트를 받는 용도일 뿐입니다. 설치된 플러그인은 `~/.claude/plugins` 아래의 별도 사본이고, `git pull`이 아니라 `claude plugin update`나 자동 갱신으로 업데이트됩니다.

### 구버전이 설치된 PC 마이그레이션

**반드시 제거 후 설치.** 같은 이름의 플러그인이 서로 다른 마켓플레이스에서 2개 설치되면 둘 다 로드되어 스킬이 중복 주입됩니다.

```bash
claude plugin uninstall ai-common-rules@local-desktop-app-uploads
```
```bash
claude plugin uninstall superpowers@superpowers-marketplace
```
```bash
claude plugin marketplace remove superpowers-marketplace
```
```bash
claude plugin marketplace remove local-desktop-app-uploads
```

v2.2.0 이하 버전에서 `superpowers`가 dependency로 딸려 설치됐다면 그것도 제거 — v2.3.0부터 번들되지 않습니다:

```bash
claude plugin uninstall superpowers@ai-common-rules-marketplace
```

이후 위 *새 PC에 설치* 절차를 그대로 진행.

> **Windows PowerShell 5.1 주의:** `&&`는 문 구분 기호로 동작하지 않습니다 — `'&&' 토큰은 이 버전에서 올바른 문 구분 기호가 아닙니다.` 한 줄에 하나씩 실행하거나 `;` / `if ($?) { ... }`로 연결하세요.

### 방치해도 최신 상태 유지하기

업스트림을 복사하지 않고 링크로 가져오는 방식은 **그 링크가 실제로 움직일 때만**
값어치가 있습니다. 그런데 **서드파티 마켓플레이스는 자동 갱신이 꺼진 채 설치됩니다** —
누군가 수동으로 update를 치기 전까지 아무것도 올라가지 않고, 방치된 프로젝트에는
바로 그 수동 조작이 영영 없습니다.

설치 스크립트가 이 설정을 켭니다. 수동으로 구성했다면 `~/.claude/settings.json`의
마켓플레이스 항목에 `autoUpdate`를 추가하세요:

```json
{
  "extraKnownMarketplaces": {
    "ai-common-rules-marketplace": {
      "source": { "source": "github", "repo": "JunDeve/ai-common-rules" },
      "autoUpdate": true
    }
  }
}
```

이 설정이 있으면 Claude Code가 세션 시작 직후 백그라운드에서 마켓플레이스를 갱신하고
설치된 플러그인을 최신 버전으로 올립니다 — 이 플러그인과 업스트림 의존성 2종 전부,
명령 한 줄 없이.

> **git submodule은 왜 안 쓰나?** submodule은 **특정 커밋에 고정**하는 장치입니다.
> 올리려면 `git submodule update --remote` → 커밋 → 푸시를 사람이 직접, 매번 해야
> 하고 clone에도 `--recursive`가 필요합니다. "방치해도 최신"과 정반대죠. 마켓플레이스
> `source` 링크는 SHA를 고정하지 않아 업스트림의 릴리스가 그대로 흘러들어옵니다.

### 필요할 때 즉시 갱신

가장 간단한 방법: 설치 스크립트를 다시 실행하세요 — `install.bat` 더블클릭(Windows) 또는 `./install.sh`. v2.7.1부터 카탈로그를 새로고침하고 관리하는 플러그인 전부(Superpowers 포함)를 업데이트하므로, 다시 실행하는 것이 곧 업데이트입니다. 끝나면 Claude Code를 재시작하세요.

이 플러그인만 직접, 백그라운드 갱신을 기다리지 않고 바로 당기려면:

```bash
claude plugin marketplace update ai-common-rules-marketplace
```
```bash
claude plugin update ai-common-rules@ai-common-rules-marketplace
```

릴리스마다 `.claude-plugin/plugin.json`의 `version`을 올릴 것 — 캐시된 버전과 같으면 Claude Code가 갱신을 건너뜁니다. 릴리스별 변경 내용은 [CHANGELOG.md](CHANGELOG.md) 참고. 플러그인 `version`과 `CLAUDE.md` 상단의 `AI AGENT CORE RULES vX.Y` 번호는 서로 별개로 관리됩니다 — 플러그인 릴리스 없이 하네스 규칙만 개정될 수 있고, 그 반대도 가능합니다.

기본 브랜치 대신 특정 태그에 고정하려면:

```bash
claude plugin marketplace add JunDeve/ai-common-rules@v2.0.5
```

이 방식은 실제로 태그가 존재하는 릴리스에만 쓸 수 있습니다 — 현재 태그 목록은 저장소에서 `git tag -l`로 확인하세요. 태그가 없는 최신 `plugin.json` 버전([CHANGELOG.md](CHANGELOG.md) 상단 안내 참고)은 기본 브랜치 추적으로만 설치할 수 있습니다. 관리자는 릴리스마다 `claude plugin tag`로 태그를 생성할 것.

### 제거

```bash
claude plugin uninstall ai-common-rules@ai-common-rules-marketplace
```
```bash
claude plugin prune
```

`prune`은 더 이상 필요 없어진 의존성 2종을 정리합니다. 카탈로그까지 지우려면 `claude plugin marketplace remove ai-common-rules-marketplace`.

### 로컬 개발용

설치 없이 작업 사본을 바로 로드:

```bash
claude --plugin-dir <ai-common-rules 경로>
```

### Claude 데스크탑 앱 (수동 업로드)

GitHub 접근이 불가할 때만. 폴더를 zip으로 압축(`.claude-plugin/plugin.json` 포함 필수) → **Code** 탭 → **Customize** → **개인 플러그인** → **플러그인 업로드**.

> 수동 업로드본은 **자동 갱신되지 않고 `dependencies`도 해석하지 않습니다** — `superpowers-developing-for-claude-code`를 따로 설치해야 합니다. 마켓플레이스 방식을 권장합니다.

---

## 흡수한 업스트림 플러그인

마켓플레이스가 업스트림 저장소를 **링크만** 합니다 — 코드 복사본도, submodule도 없음. 독립적으로 갱신됩니다.

| 플러그인 | 업스트림 | 역할 |
|---|---|---|
| `superpowers-developing-for-claude-code` | [obra/superpowers-developing-for-claude-code](https://github.com/obra/superpowers-developing-for-claude-code) | 플러그인·스킬·MCP 서버 제작용 스킬 + 공식 문서 동봉 |

입맛대로 고치고 싶어지면 → fork 후 `.claude-plugin/marketplace.json`의 `source` URL 한 줄만 교체. 구조 변경 불필요.

---

## 하네스 (CLAUDE.md)

플러그인을 켜면 모든 세션에서 적용. 별도 호출 불필요.

**어떻게 들어오나.** Claude Code는 플러그인 루트의 `CLAUDE.md`를 로드하지 않습니다(`claude plugin validate`가 정확히 이 점을 경고합니다). 그래서 이 플러그인을 설치하는 것만으로는 이 규칙들이 적용된 적이 없었습니다. `SessionStart` 훅(`hooks/scripts/inject_harness.cjs`)이 파일을 출력하고, Claude Code가 그 출력을 세션 시작, 재개, `/clear`, 압축 직후마다 컨텍스트에 추가합니다. 출력은 10,000자로 제한되므로 `CLAUDE.md`가 그걸 넘으면 `scripts/validate.py`가 실패합니다. 훅은 Node가 필요하고, 없으면 세션은 정상 시작되지만 하네스는 조용히 빠집니다. 주입되는 텍스트가 플러그인 위치를 알려주므로 규칙이 이름만 부르는 온디맨드 파일(`PATTERNS.md`, `PLAYWRIGHT.md`)을 어느 프로젝트에서도 찾을 수 있습니다. 이 저장소 자체를 열면 `CLAUDE.md`가 프로젝트 파일과 훅으로 두 번 로드되지만 무해합니다.

### 역할

- **응답 식별자 (내부 신호 전용)** — Claude가 자기 행동을 내부적으로 분류하는 데 쓰지만, **사용자에게 보이는 답변에는 출력하지 않습니다.** 같은 의미를 자연어로 씁니다.

| 식별자 | 해당 조건 | 화면에는 대신 |
|---|---|---|
| `[PLAN]` | 미실행 계획, 사용자 승인 대기 | "계획: … 진행할까요?" |
| `[CAUTION]` | 파괴적 작업 전 경고 — 재승인 필수 | "주의: …" + 영향범위 + 재확인 질문 |
| `[CRITICAL]` | 보안 위협 — 즉시 중단 | "중단합니다: …" + 사유 |
| `[CONFIDENCE:LOW]` | 추론 불확실성 높음 | "확실하지 않음: …" + 근거 |

선택 식별자(`[ANALYSIS]` `[CODE]` `[INFO]` `[QUESTION]` `[REF]`)는 답변에 아예 쓰지 않습니다.

- **승인 워크플로우** — 실행 전 목적·대상 파일·영향 범위·보안 체크 보고 필수. 명시적 승인 후에만 실행 시작.

- **보안 가드레일** — API Key·secrets 마스킹(`[MASKED]`), 시스템 경로 차단(`[CRITICAL]`), 영향 파일 5개↑ 시 `[CAUTION]` + Git checkpoint 권고.

- **토큰 압축 (Caveman Lite)** — 관사·필러·인사 제거. 단편 문장·약어·인과 화살표 사용. `[CAUTION]`/`[CRITICAL]` 블록에서는 압축 해제. 이름·발상은 [`JuliusBrussee/caveman`](https://github.com/JuliusBrussee/caveman)에서 인용 — 차이점은 [아래](#caveman--토큰-압축-인용이지-복제가-아니다) 참조.

- **완료 조건과 자체 검수** — 작업을 시작할 때 "무엇이 끝인지"와 확인 방법을 정합니다. 증거(캡처·측정값·테스트 결과)가 있을 때만 완료라고 하고, 확인 못 한 것은 따로 적습니다. 눈에 보이는 결과물은 보여주기 전에 직접 보고 뚫림·떠 있음·잘림·겹침을 최대 3회까지 고칩니다.

- **피드백 루프** — `UserPromptSubmit` 훅이 지적을 네 종류로 나눕니다. 대응이 서로 달라야 하기 때문입니다: *방향*("틀렸어" → 방법 변경), *완성도*("별로", "어색" → 방향은 유지하고 품질을 올림), *양*("좁아", "작아" → 숫자를 티 나게 변경), *결함*("짤려", "겹쳐" → 재현·수정·재확인). 각 지적은 해당 프로젝트 루트의 `QA_CHECKLIST.md`에 점검 항목으로 쌓여서, 플러그인을 업데이트해도 남고 다음 결과를 보여주기 전에 먼저 읽습니다. 같은 항목이 두 번 나오면 방법을 바꿉니다. 훅은 표현을 보고 찾기 때문에 일부는 놓치고 가끔 평범한 문장에도 반응합니다. 잘못 반응해도 알림 한 줄이 추가될 뿐입니다. 결과물이 아닌 Claude의 습관 문제는 계속 `PATTERNS.md`에 기록하고 Hits는 `scripts/bump_pattern_hits.py`가 올립니다. **알려진 한계:** 플러그인으로 설치하면 `PATTERNS.md`는 업데이트 때 교체되는 버전별 캐시에 있어서 그 Hits는 체크아웃에서만 유지됩니다.

- **Playwright MCP 규칙** — Snapshot 우선 워크플로우, capability 게이팅, 보안 가드레일 적용. 전체 규칙은 `PLAYWRIGHT.md`에 기재 (브라우저 작업 시 온디맨드 로드).

---

## 보안 훅

`CLAUDE.md`의 `## SECURITY` 규칙은 프롬프트 지시입니다 — Claude가 상황을 잘못 판단하면 어길 수 있습니다. 아래 규칙들은 대신 tool 호출이 실행되기 전에 `hooks/hooks.json`의 `PreToolUse` 훅으로 차단합니다. 플러그인은 `settings.json`으로 이걸 배포할 수 없습니다 (Claude Code는 플러그인 자체 `settings.json`에서 `agent`/`subagentStatusLine` 키만 읽습니다) — `hooks/hooks.json`이 공식 지원 방식이며, 파일 규칙으로 자동 인식돼 `plugin.json` 수정이 필요 없습니다.

(`hooks/hooks.json`에는 차단과 무관한 `UserPromptSubmit` 훅도 있습니다 — 위 피드백 루프 항목 참고.)

| 차단 패턴 | 대응하는 `CLAUDE.md` 규칙 |
|---|---|
| `Read(**/.env*)`, `Read(//**/.env*)` | Zero-Exfiltration |
| `Bash(cat *.env*)`, `Bash(type *.env*)`, `PowerShell(Get-Content *.env*)` | Zero-Exfiltration |
| `Bash(rm -rf *)`, `PowerShell(Remove-Item *-Recurse*)` | Destructive Gate / 안티패턴 T05 |
| `git push --force*`, `git push -f *` (Bash·PowerShell 모두) | Destructive Gate |
| `git reset --hard*` (Bash·PowerShell 모두) | Destructive Gate |
| `Bash(sudo *)`, `PowerShell(sudo *)`, `PowerShell(Start-Process *RunAs*)` | Destructive Gate |

PowerShell은 Bash와 별개의 도구이면서 Windows의 기본 셸이라서, Bash만 매칭하면 PowerShell 호출은 전부 규칙 밖에 남습니다. `scripts/validate.py`는 Bash 그룹이 있는데 PowerShell 그룹이 없으면 실패합니다. Claude Code가 매칭 전에 PowerShell 별칭을 정규화하므로 `Get-Content` 규칙은 `cat`, `type`, `gc`도 덮도록 되어 있습니다. `Read` 규칙이 두 개인 이유: 첫 번째(`**/.env*`)는 gitignore식 패턴이라 작업 디렉터리 안에서만 매칭되고, `//**/.env*`는 파일시스템 루트에 고정된 형태라 디스크 어디서든 매칭됩니다. Windows에서는 경로가 먼저 POSIX 형태로 정규화됩니다(`C:\Users\x` → `/c/Users/x`).

규칙마다 항목이 두 개입니다. 첫 번째는 스크립트로 판단하지 않고 무조건 차단(`exit 2`)합니다 — `if` 매처가 이미 정확한 패턴으로 좁혀놨고, 인라인 명령어는 Claude Code가 Git Bash로 실행하든 PowerShell로 실행하든(Windows에 Git Bash가 없으면 PowerShell로 대체) 동일하게 동작해야 하는데, `exit <code>`만이 둘에서 같은 의미를 보장하기 때문입니다. 인터프리터도 필요 없어서 Node가 없는 PC에서도 규칙이 그대로 차단합니다. 스크립트 기반 훅이었다면 거기서는 *열린 채로* 실패합니다 — 실행 실패는 차단으로 취급되지 않기 때문입니다.

두 번째 항목은 `hooks/scripts/explain_block.cjs`를 실행해 차단 이유를 stderr로 출력합니다. 이게 없으면 차단 시 `No stderr output`만 보입니다. 규칙에 순수 `exit 2` 항목이 빠지면 `scripts/validate.py`가 실패시킵니다.

**막히면 안 되는 명령이 막힐 때.** Claude Code가 Bash 명령을 확신 있게 파싱하지 못하면 `if` 필터가 걸린 훅을 전부 실행하므로 deny 규칙은 닫힌 쪽(fail closed)으로 동작합니다. 흔한 원인은 heredoc 안에서 따옴표 밖의 작은따옴표가 홀수 개인 경우입니다 — 예를 들어 파이썬 `'''` 문자열 안의 apostrophe. 명령을 단순화하거나 스크립트를 파일로 먼저 쓴 뒤 실행하세요.

**이 규칙들이 막지 못하는 것.** 패턴 매칭이고, Claude Code 공식 문서도 `if` 필터를 최선 노력(best-effort)이라 부르며 확실한 차단에는 권한 시스템을 권합니다. 실제로는:

- 인자 변형은 빠져나갑니다: `rm -fr`, 쪼갠 플래그, `Remove-Item -r` 같은 PowerShell 파라미터 축약.
- `.env`를 읽는 다른 방법은 막지 못합니다: `head`, `grep`, `Select-String`. Claude Code는 Grep과 Glob에 `Read` 규칙을 최선 노력으로만 적용합니다.
- 작업 디렉터리 밖 `.env` 규칙(`//**/.env*`)과 PowerShell 별칭 처리는 문서 기준이고, 여기서 실제로 돌려보지는 않았습니다. Bash 규칙과 디렉터리 안 `Read` 규칙은 실제로 확인했습니다.

**확실한 차단은 직접 선택해서 켜세요.** 플러그인은 `permissions`를 배포할 수 없지만(위 참고), 내 `~/.claude/settings.json`에는 deny 규칙을 넣을 수 있습니다. `if` 필터와 달리 권한 시스템은 Claude Code가 강제합니다. 이 저장소는 설정 파일을 건드리지 않습니다. 문법은 permissions 문서에서 가져온 것이고 여기서 테스트하지는 않았습니다:

```json
{
  "permissions": {
    "deny": [
      "Read(//**/.env*)",
      "Bash(rm -rf *)",
      "Bash(git push --force*)",
      "Bash(git push -f *)",
      "Bash(git reset --hard*)",
      "PowerShell(Remove-Item *-Recurse*)",
      "PowerShell(git push --force*)",
      "PowerShell(git push -f *)",
      "PowerShell(git reset --hard*)"
    ]
  }
}
```

---

## 스킬

슬래시 커맨드 — 호출 전까지 비활성 상태.

### `/grill-me`

**역할:** 실행 전 플랜을 스트레스 테스트. 결정 트리의 모든 가지를 해소해 성급한 계획 제출을 방지.

**언제 사용:** 비자명한 작업을 시작하기 전. 호출 후 계획을 설명하면 Claude가 한 번에 한 질문씩 인터뷰.

```
/grill-me
auth 모듈을 세션 방식에서 JWT로 리팩터할 계획이야
```

실행 흐름:
1. 범위·리스크·대안·엣지케이스를 한 질문씩 확인
2. 각 질문에 권장 답변 제시
3. 코드베이스를 직접 탐색해 스스로 답할 수 있는 질문은 자동 처리
4. 결정 트리가 완전히 해소될 때까지 반복

---

### `/improve-codebase-architecture`

**역할:** 코드베이스의 구조적 개선 기회 탐지. 얕은 모듈을 찾아내고 리팩터를 제안하며 협업 설계를 진행.

**언제 사용:** 코드베이스가 탐색하기 어렵거나, 모듈 간 결합이 강하거나, 테스트 가능성을 높이고 싶을 때.

```
/improve-codebase-architecture
```

실행 흐름:
1. `CONTEXT.md`(도메인 용어 사전)와 `docs/adr/`(아키텍처 결정 기록) 읽기 (존재 시)
2. 인터페이스 레버리지가 낮은 모듈(깊이 개선 후보) 목록 제시
3. 후보 선택 → Claude와 함께 설계 트리 탐색
4. 부수 효과: 미지 용어는 `CONTEXT.md`에 추가, 기각된 후보는 `docs/adr/`에 ADR 제안

최초 실행 시 프로젝트에 자동 생성:
- `CONTEXT.md` — 도메인 용어 사전
- `docs/adr/` — 아키텍처 결정 기록

---

### `/frontend-design`

**출처:** Anthropic 공식 `frontend-design` 스킬을 가져온 것 — 이 저장소의 나머지 5개 스킬은 자체 제작이지만 이것만 다릅니다. `superpowers-developing-for-claude-code`처럼 업스트림 링크 방식([흡수한 업스트림 플러그인](#흡수한-업스트림-플러그인) 참고) 대신 내부에 그대로 포함한 이유는 Anthropic이 이걸 별도 플러그인 저장소로 배포하지 않기 때문입니다.

**역할:** 코딩 전 명확한 미적 방향을 확정하고 개성 있는 프로덕션 UI 생성. AI 기본값(Inter 폰트, 보라 그라디언트, 예측 가능한 레이아웃) 회피.

**언제 사용:** 컴포넌트·페이지·앱을 통계적 평균이 아닌 의도된 디자인으로 만들고 싶을 때.

```
/frontend-design
로그인 페이지 만들어줘, React 기반
```

실행 흐름:
1. 목적·대상·기술 제약 분석
2. 코딩 전 구체적인 미적 방향 확정 (예: brutalist, retro-futuristic, editorial 등)
3. 해당 방향에 맞는 타이포·색상·모션·레이아웃이 적용된 프로덕션 코드 출력 (HTML/CSS/JS, React, Vue 등)
4. 매 생성마다 의도적으로 다른 결과 — 동일한 스타일로 수렴하지 않음

---

### `/next-move`

**역할:** 저장소의 증거로 프로젝트가 어디서 멈췄는지 복원하고, 다음 한 수 후보 3개를 제시한 뒤 선택된 것을 `writing-plans`(번들되지 않은 `superpowers` 소속) 같은 계획 스킬이 설치돼 있으면 그쪽으로, 없으면 사용자에게 바로 넘김.

**언제 사용:** 오랜만에 프로젝트를 다시 열 때, 넘겨받은 낯선 저장소를 파악할 때, "여기서 뭘 해야 하지?"에 대한 솔직한 답이 "기억 안 남"일 때.

```
/next-move
```

실행 흐름:

1. **정적 수집** — 커밋 리듬, 브랜치 divergence, stash, 미커밋 작업, 날짜가 매겨진 `TODO`/`FIXME`, 마커파일 기반 스택 탐지, README 주장과 실제의 대조, CI 존재 여부. 읽기 전용, 부작용 없음.
2. **타임라인** — 증거가 말해주는 것만 한 문단으로 서술. 모든 주장은 수집값으로 역추적 가능하며, 의도는 추측하지 않음.
3. **실행 게이트** — 빌드·테스트는 주의 수준 승인 후에만 실행. 의존성 설치는 작업 트리를 변경하므로 테스트 실행과 분리해 고지. 거부해도 스캔은 중단되지 않고, 검증 수준이 낮아진 사실이 기록됨.
4. **후보** — 3개, 각각 근거가 된 증거를 명시하고 임팩트·비용·리스크를 H/M/L로 표기. **작업을 폐기하는 것도 정당한 후보.** 하나를 고르면 `PROJECT_STATE.md`를 쓰고, `writing-plans`가 있으면 호출하고 없으면 후보와 증거를 사용자에게 바로 돌려줌.

실행 명령은 스킬에 하드코딩하지 않고 탐지된 마커파일에서 읽어냅니다 — 새 생태계 지원에 추가 비용이 없습니다. 일치하는 마커파일이 없으면 추측하지 않고 질문합니다.

산출물과 stale 판정 기준은 [`PROJECT_STATE.md`](#project_statemd) 참조.

### `/find-app`

**역할:** "X 같은 기능이 갖고 싶다"를 짧고 순위가 매겨진 후보 목록으로 바꿔줍니다. `/reverse-port`를 시작하기 전에 어떤 앱을 분석할지 미리 알 필요가 없게 해줍니다.

**언제 사용:** 원하는 건 아는데 그게 이미 어디에 있는지 모를 때. 수동 전용(`disable-model-invocation`).

```
/find-app
오프라인에서도 되는, 드래그로 순서 바꾸는 칸반 보드
```

고정된 순서로 찾고, 강한 오픈소스 후보가 나올 때만 일찍 멈춥니다:

1. **오픈소스 먼저** — `gh search`와 웹 검색으로 찾고, 후보마다 라이선스와 그 기능이 설명만이 아니라 실제로 구현돼 있는지 확인. 진짜 일치하는 게 있으면 소스를 읽으면 되고, 리버스 엔지니어링이 필요 없으며 라이선스 문제도 훨씬 단순합니다.
2. **이 PC에 설치된 것** — 애플리케이션 설치 디렉터리(사용자 데이터는 절대 안 봄)를 읽기 전용으로 훑어 분석할 만한 앱을 찾고, REA로 얼마나 분석하기 쉬운지 등급을 매깁니다. Electron과 .NET은 쉽고 네이티브 코드는 Ghidra가 필요합니다.
3. **그 외 알려진 앱** — 웹 근거만 사용하고, 후보마다 *verified*(페이지를 열어 기능이 보임) 또는 *unverified*로 표시합니다.

후보 최대 6개 표와 준비된 한 줄 `/reverse-port <앱> — <기능>`을 받습니다. `/reverse-port`는 수동 전용이라 그 줄은 직접 입력하세요. 이 스킬은 찾기만 합니다: 다운로드·설치·clone을 하지 않고, 도구를 사전 승인하지 않아 모든 명령이 평소처럼 권한 프롬프트를 거칩니다. 한계는 웹 검색과 같습니다 — 폐쇄형 앱은 검색 결과에 따라 목록 품질이 달라지고, 그래서 모든 주장에 출처를 답니다.

### `/reverse-port`

**역할:** 이미 가진 소프트웨어(앱·바이너리·패키지)에서 기능 하나가 어떻게 동작하는지를 [REA](https://github.com/morluto/rea)로 배포 산출물에서 파악하고, 그 동작을 내 프로젝트로 이식.

**언제 사용:** 실행은 해볼 수 있지만 소스는 못 보는 기능을 이해하고 다시 구현하고 싶을 때. 수동 전용(`disable-model-invocation`) — Claude가 알아서 시작하지 않습니다.

```
/reverse-port
/path/to/app의 내보내기 대화상자가 파일을 만드는 방식을 찾아서 이 프로젝트에 이식해줘
```

실행 흐름:

1. **권한 게이트** — 대상이 내 것인지, 분석할 라이선스·권한이 있는지 먼저 확인. 제3자 독점 소프트웨어면 코드·에셋이 아니라 동작(입력·출력·엣지케이스·포맷) 수준에서만 진행. DRM·라이선스 검사·안티치트·접근 통제 우회는 즉시 중단.
2. **실행 게이트** — REA는 버전 고정된 일회성 `npx -y rea-agents@6.5.0 <command>`로 실행. 정적 명령은 대상을 실행하지 않고, 대상 실행·디버그 포트 연결·`adb`·트래픽 캡처는 먼저 주의 수준의 명시적 승인 필요. Bash를 사전 승인하지 않으므로 모든 명령이 평소처럼 승인 프롬프트를 거침.
3. **증거 보고** — 모든 주장을 REA 출력의 모듈·함수·경로에 연결하고 관측/추론으로 표시, REA가 알려준 미확인 사항도 그대로 전달.
4. **이식** — 동작 명세 먼저, 그다음 내 프로젝트용 계획, 그다음 새로 구현. 제3자 대상은 추출한 코드를 붙여넣지 않음.

REA는 번들되지 않고 Claude Code에 아무것도 등록하지 않습니다 — 이유는 [관련 프로젝트](#관련-프로젝트) 참고. 대상별 명령(JavaScript/Electron, .NET, SQLite, Go, Rust, 네이티브)은 스킬 자체에 있습니다. Windows에서 네이티브 분석은 Ghidra가 미리 설치돼 있어야 하고, 일부 REA 워크플로는 Linux 전용입니다.

### 커버리지: 이 스킬들이 못 닿는 지점

```
[시작] ── [설계] ────── [구현] ───────── [리팩터] ──────────── [인수인계]
  ?      grill-me   frontend-design   improve-codebase-...     next-move
```

계획도 없고 반응할 기존 코드도 없는 빈 저장소에서 시작하는 지점은 이 저장소의 어떤 스킬도 다루지 않습니다. `brainstorming`이 정확히 이 지점을 다루는 `superpowers`는 v2.3.0부터 이 플러그인·마켓플레이스에 번들되지 않지만, v2.6.0부터 설치 스크립트(`install.bat` / `install.ps1` / `install.sh`)가 별도 플러그인으로 자체 마켓플레이스 `obra/superpowers-marketplace`에서 함께 설치합니다. 수동 설치했다면 `claude plugin marketplace add obra/superpowers-marketplace` 후 `claude plugin install superpowers@superpowers-marketplace`로 추가하거나, 이미 손에 쥔 계획에서 시작하세요.

---

## MCP 서버 (항시 가동)

모두 `plugin.json`에 번들되어 플러그인 활성화 시 자동 시작. 별도 설치·API 키 불필요.

### Playwright

**역할:** Claude가 브라우저를 직접 제어 — 페이지 탐색, 요소 클릭, 폼 입력, 스크린샷, 접근성 트리 검사 등.

**동작 방식:** 기본적으로 Snapshot 모드 사용 (접근성 트리 → ref 기반 조작, ~300 토큰). Vision 모드는 접근성 트리를 사용할 수 없는 캔버스·SVG UI에만 사용.

| 툴 카테고리 | 예시 |
|---|---|
| 탐색 | `browser_navigate`, `browser_navigate_back` |
| 조작 | `browser_click`, `browser_fill`, `browser_type`, `browser_select_option` |
| 검사 | `browser_snapshot` (권장), `browser_take_screenshot` |
| 유틸리티 | `browser_wait_for`, `browser_evaluate`, `browser_close` |

표준 워크플로우: `browser_navigate` → `browser_snapshot` → ref로 조작 → `browser_snapshot` → 반복 → `browser_close`

하네스 규칙(Snapshot 우선, capability 게이팅, 보안 가드레일)은 `CLAUDE.md`를 통해 자동 적용.

### Context7

**역할:** Claude가 작업 중인 라이브러리·프레임워크의 최신 공식 문서를 실시간으로 가져옴. 잘못된 props·deprecated API·버전 불일치 방지.

**동작 방식:** React, Next.js, Tailwind 등 알려진 라이브러리 코드 작성 시 Context7이 실시간 레지스트리를 조회해 정확한 API 레퍼런스를 컨텍스트에 주입.

별도 설정 불필요. 플러그인 활성화만 하면 즉시 동작.

---

## 플래닝 및 태스크 추적

플래닝·태스크 추적은 Claude Code 내장 기능에 그대로 위임합니다. 이 플러그인이
쓰는 유일한 파일은 `PROJECT_STATE.md`이고, 이것은 `/next-move`의 **산출물**이지
작업 중 계속 갱신되는 로그가 아닙니다.

| 역할 | 도구 |
|---|---|
| 계획 수립 | Claude Code 플랜 모드 |
| 태스크 추적 | TodoWrite |
| 방치된 프로젝트 복귀 | `/next-move` |
| 플랜 스트레스 테스트 | `/grill-me` |
| 구조 개선 | `/improve-codebase-architecture` |
| UI 생성 | `/frontend-design` |

### `PROJECT_STATE.md`

`/next-move`가 스캔을 마칠 때 대상 프로젝트 루트에 생성됩니다. 어디서 멈췄는지,
그 판단의 근거가 된 증거, 제시된 후보와 선택된 후보를 기록합니다.

나중 세션이 이 문서를 신뢰해도 되는지는 두 필드가 결정합니다:

- `Verified:` — 실제로 검증된 범위. 실행 게이트를 거부했다면 "빌드·테스트 미실행"이
  문서에 박히므로, 돌린 적 없는 테스트를 통과한 것으로 오인할 수 없습니다.
- `Invalidation` — 스캔 시점의 커밋. 현재 HEAD와 다르면 그 문서는 stale이고
  `/next-move`를 다시 돌려야 합니다.

이것이 `PATTERNS.md` T06을 실제로 동작하게 만드는 지점입니다 — T06은 이전 세션
결정의 현재 유효성 검증을 요구하고, HEAD 대조가 바로 그 검증입니다.

---

## 관련 프로젝트

### Caveman — 토큰 압축, 인용이지 복제가 아니다

`CLAUDE.md`의 `TOKEN COMPRESSION (Caveman Lite)` 규칙은 이름과 핵심 발상 — 코드·명령어·경로·에러 메시지는 그대로 두고 주변 산문만 압축 — 을 [`JuliusBrussee/caveman`](https://github.com/JuliusBrussee/caveman)(출력 토큰 약 65%, 입력 토큰 약 33% 절감으로 측정됨)에서 가져왔습니다. 차이점: caveman은 어떤 클라이언트에도 붙는 프록시로 입출력 양방향을 압축하지만, 이 저장소의 버전은 Claude Code 전용 **출력 규율**로 모델 앞단이 아니라 응답 식별자·Delta Report 포맷과 직접 결합돼 있습니다.

### Claude Mem — 의도적 제외

[`thedotmack/claude-mem`](https://github.com/thedotmack/claude-mem)은 업스트림에서 "Grok Mem"으로 리브랜딩됐습니다 (패키지명은 여전히 `claude-mem`) — Claude Code 전용에서 에이전트 전반으로 범위를 넓힌 것이고, 아래 배제 판단은 이 이름과 무관하게 그대로 유지됩니다.

Claude Mem/Grok Mem은 세션 간 지속 메모리(SQLite + 벡터 스토어, 툴 사용 기록 자동 요약)를 추가합니다. Claude Code의 내장 auto-memory 시스템을 이미 쓰고 있다면 건너뛰세요 — 둘 다 켜면 컨텍스트가 중복 주입되고 프로젝트 상태의 단일 진실 소스가 사라집니다. 메모리 레이어를 배제한 판단은 이 저장소 자체의 대체재가 단단할 때만 성립합니다 — `PATTERNS.md`의 피드백 루프도 이제 프롬프트에만 의존하지 않습니다 ([피드백 루프](#하네스-claudemd) 참고): 감지와 Hits 카운팅 모두 Claude가 알아서 기억해야 하는 일이 아니라 훅으로 강제됩니다.

### REA — 분석 엔진, 번들이 아니라 호출

`/reverse-port`는 [`morluto/rea`](https://github.com/morluto/rea)(npm의 `rea-agents`, MIT)를 `npx -y rea-agents@6.5.0`으로 구동합니다. Playwright·Context7처럼 플러그인 의존성이나 번들 MCP 서버로 넣지 않은 건 의도적입니다:

- **무게.** MCP 툴이 172개이고, REA 자체 측정으로 클라이언트가 지연 로딩하지 않을 때 툴 정의만 약 496 KB(`compact` 프로파일로 약 290 KB)입니다. 매 세션마다 등록하면 이 하네스의 토큰 절감 원칙에 반하고, 일회성 CLI 호출은 쓰기 전까진 비용이 0입니다.
- **위험 등급.** 대상 실행, 디버거 연결, 트래픽 캡처, Android 기기 조작이 가능합니다. 자체 [SECURITY.md](https://github.com/morluto/rea/blob/rea-agents-6.5.0/SECURITY.md)가 샌드박스가 아니라고 밝히고, `hooks/hooks.json`의 deny 규칙은 Bash 툴만 막고 MCP 호출은 막지 못합니다.
- **출처.** 메인테이너 1인이 대부분을 작업했고 npm 패키지는 2026년 7월에 생성됐습니다. 이 저장소는 코드를 감사하지 않았고, 배포 패키지에 설치 스크립트가 선언돼 있지 않다는 것만 확인했습니다. 버전 고정은 일부러 수동입니다: 자동이 아니라 릴리스 노트를 읽은 뒤 올립니다.

REA의 [DISCLAIMER](https://github.com/morluto/rea/blob/rea-agents-6.5.0/DISCLAIMER.md)는 독점 소프트웨어 복제, DRM·라이선스 우회, 무권한 접근을 제외합니다. `/reverse-port`가 권한부터 묻는 것도 같은 이유입니다.

---

## 개발

이 저장소는 markdown과 JSON만 배포하므로 컴파일 대상도, 테스트 스위트도 없습니다.
대신 깨지는 것은 구조이고, `scripts/validate.py`가 정확히 그것을 검사합니다:

```bash
python scripts/validate.py
```

| 검사 | 잡아내는 것 |
|---|---|
| 매니페스트 파싱 + 마켓플레이스가 이 플러그인을 포함 | 설치 시점에 터지는 잘못된 `plugin.json`·`marketplace.json` |
| 모든 `dependencies` 항목이 마켓플레이스 안에서 해석됨 | 존재하지 않는 대상을 가리키는 의존성 — 여기가 아니라 **사용자 PC에서** 실패함 |
| 각 `SKILL.md`의 frontmatter 파싱 + `name`이 디렉터리명과 일치 | `/<name>`으로 호출이 조용히 안 되는 스킬 |
| 상대 경로 `.md` 링크 해석 | 작성된 적 없는 파일을 가리키는 문서 |
| 두 README의 섹션 개수 동일 | 한쪽에만 추가하고 다른 쪽을 잊은 섹션 |

`.github/workflows/validate.yml`이 `master` push와 모든 PR에서 이를 실행하고,
Claude Code가 이 저장소를 마켓플레이스로 clone할 때와 동일한 방식으로 매니페스트를
다시 읽는 단계를 추가로 수행합니다.

모든 검사 항목은 해당 실수가 실제로 `master`에 한 번씩 들어간 적이 있어서 생겼습니다.
