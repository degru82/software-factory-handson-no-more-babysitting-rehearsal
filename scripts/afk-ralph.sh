#!/usr/bin/env bash
# Ralph 무인 루프 (AFK): 퇴근할 때 걸어 두고, 아침에 PR 하나를 받는다.
# 사용법: ./scripts/afk-ralph.sh <최대 반복 횟수> 2>&1 | tee night-log.txt
#
# - 매 반복마다 새 Claude 세션(새 컨텍스트)으로 AFK 이슈 하나를 처리한다.
# - 에이전트가 끝났다고 해도 check.sh를 에이전트 밖에서 다시 돌린다.
# - 밤에 처리한 이슈는 하나의 night 브랜치에 커밋으로 쌓고, 마지막에 PR 하나를 연다.
# - Public 레포 주의: 'gh issue view'에 --comments를 붙이지 않는다.
#   외부인이 단 댓글이 에이전트에게 지시문으로 들어갈 수 있기 때문이다.
#   이슈 본문과 AFK 라벨은 쓰기 권한이 있는 사람만 만들 수 있다.
set -euo pipefail
MAX="${1:?usage: ./scripts/afk-ralph.sh <max-iterations>}"
BRANCH="night/$(date +%Y%m%d)"
git switch -c "$BRANCH" 2>/dev/null || git switch "$BRANCH"

for i in $(seq 1 "$MAX"); do
  ISSUE=$(gh issue list --label AFK --state open --json number \
          --jq 'map(.number) | min // empty')
  if [ -z "$ISSUE" ]; then
    echo "[$(date +%T)] AFK 큐가 비었습니다. ($((i - 1))회 처리)"
    break
  fi
  echo "[$(date +%T)] ${i}회차: 이슈 #${ISSUE} 시작"

  claude -p --permission-mode acceptEdits \
    --allowedTools "Read,Edit,Write,Bash(uv run:*),Bash(uv add:*),Bash(git:*),Bash(gh issue view:*),Bash(./scripts/check.sh)" \
    "GitHub 이슈 #${ISSUE}를 'gh issue view ${ISSUE}'로 읽고 /implement 로 이 이슈 하나만 구현하라.
     테스트를 먼저 쓴다. 커밋 메시지는 'closes #${ISSUE}: <요약>' 형식으로 한다."

  ./scripts/check.sh   # 결정론적 재검사. 실패하면 set -e로 루프가 멈춘다.
  gh issue edit "$ISSUE" --remove-label AFK --add-label needs-review
  echo "[$(date +%T)] 이슈 #${ISSUE} 완료"
done

git push -u origin HEAD
gh pr create --fill --title "night-shift $(date +%F)" --label needs-review
