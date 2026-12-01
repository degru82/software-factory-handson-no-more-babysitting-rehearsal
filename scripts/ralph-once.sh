#!/usr/bin/env bash
# Ralph 1회 실행 (HITL): 사람이 지켜보는 앞에서 이슈 하나만 처리한다.
# 사용법: ./scripts/ralph-once.sh <issue-number>
# Public 레포 주의: 'gh issue view'에 --comments를 붙이지 않는다 (외부인 댓글 = 외부 지시문).
set -euo pipefail
ISSUE="${1:?usage: ./scripts/ralph-once.sh <issue-number>}"

claude --permission-mode acceptEdits \
"GitHub 이슈 #${ISSUE}를 'gh issue view ${ISSUE}'로 읽어라.
선행(blocked by) 이슈가 아직 구현되지 않았다면 구현하지 말고 이유만 말하라.
/implement 로 이 이슈 하나만 구현하라. 테스트를 먼저 쓴다.
커밋 메시지는 'closes #${ISSUE}: <요약>' 형식으로 한다."
