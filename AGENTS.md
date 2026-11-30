# AGENTS.md
SoR 문서를 요구사항 단위로 분절·분류하는 Python CLI.

- 용어는 GLOSSARY.md를 따른다.
- 설계 결정은 docs/adr/를 따른다.
- 테스트를 먼저 쓴다 (red → green → refactor).
- 완료 조건: ./scripts/check.sh 통과 (커밋 훅이 강제함).
- 이슈 하나 = 커밋 하나. 커밋 메시지는 "closes #N: <요약>".
