# Software Factory Hands-on: No More Babysitting

> 에이전트 옆에 붙어 앉아 지켜보는 "베이비시터 단계"에서 벗어나,
> 낮에 설계와 티켓을 쓰고, 밤에 에이전트에게 맡기고, 아침에 PR을 검증하는 공장을 직접 지어 보는 워크숍입니다.

## 무엇을 만드나

SoR(Statement of Requirements) 문서를 요구사항 단위로 **분절**하고, 비슷한 요구사항을 **묶은** 뒤,
각 묶음을 담당 **파트**(전장 / 샤시 / 파워트레인 / 바디)로 **분류**하는 CLI입니다.

> 이 레포의 모든 SoR 문서와 골든셋은 워크숍용 **가상 데이터**입니다.
> 등장하는 차종, 회사, 수치는 실제와 관계없습니다.

## 워크숍 범위

| | 이 워크숍 | 실제 프로젝트 환경 (별도 To-do) |
|---|---|---|
| 코딩 에이전트 | Claude Code | Foundry 경유 모델 |
| 레포 / 이슈 | GitHub / GitHub Issues | Azure Repos / Azure Boards |
| 야간 루프 | 로컬 bash 스크립트 (Ralph loop) | Azure Pipelines 스케줄 |

## 레포 구성

| 레포 | 용도 |
|---|---|
| `software-factory-handson-no-more-babysitting-rehearsal` (이 레포) | 리허설 결과. 체크포인트 브랜치, 이슈, 야간 PR이 모두 남아 있음 |
| `software-factory-handson-no-more-babysitting-live` | 워크숍 당일 빈 상태에서 직접 만든 레포 |

## 체크포인트 브랜치

따라 하다 뒤처지면 해당 브랜치를 보고 따라오세요.

| 브랜치 | 하루 시점 | 상태 |
|---|---|---|
| `step-00-empty` | — | README만 있음 |
| `step-01-day0` | Day 0 | 공장 바닥: 검사 스크립트, 커밋 훅, CI, 가상 데이터, 골든셋, 평가 스크립트 |
| `step-02-grilled` | 월요일 낮 | GLOSSARY.md, ADR (리허설 후 추가) |
| `step-04-night1` | 월요일 밤 | 티켓 #2 구현 (리허설 후 추가) |
| `step-05-night-all` | 월요일 밤 | 야간 루프 결과 (리허설 후 추가) |
| `step-06-corrected` | 화요일 아침 | import-linter 계약 + 교정 (리허설 후 추가) |
| `step-07-retro` | 금요일 | 회고 반영 (리허설 후 추가) |

## 직접 따라 하기

필요한 환경: macOS, Python 3.12, [uv](https://docs.astral.sh/uv/), GitHub CLI(`gh auth login`), Claude Code,
Matt Pocock 스킬(`claude plugin install mattpocock-skills@claude-plugins-official`)

```bash
git clone https://github.com/<owner>/software-factory-handson-no-more-babysitting-rehearsal.git
cd software-factory-handson-no-more-babysitting-rehearsal
git switch step-01-day0
git config core.hooksPath .githooks
uv sync
./scripts/check.sh
```

## 참고 자료

- Matt Pocock — AI Hero (aihero.dev), mattpocock/skills
- Lauren Tan (poteto) — "All Code Is Slop (Except Mine)", AI Engineer
- James Phoenix — "The Five Levels Are Gated by Verification, Not Intelligence"
