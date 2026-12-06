# Group 89 — shared agent contract

Applies to Codex, Claude Code, Antigravity and any AI assistant, regardless of auto-loaded rules. Before editing, read PROJECT_PLAN_AGENT.md, TASKS.md, AI_USAGE.md, docs/HANDOFF.md and WORKLOG.md (if created); inspect git status/branch and local changes. Plan section 0 governs permissions. If a conflict or missing file exists, preserve work and report.

- Scope: infrastructure, reproducible dataset generation/download, build/test scaffolding, benchmark tools, documentation, LaTeX; explanation and review suggestions only for human-owned algorithms. No implementation, refactoring or optimization of Dot Product, K-means or initializers. No library substitution. No fake outputs or benchmark results. NOT_IMPLEMENTED must be non-success.
- Bootstrap: one agent executes INFRA-00..07. Later sessions act only on assigned task IDs. One writer per task/path; separate branch/worktree for concurrent work, no overwriting other work. Do not assume prior sessions succeeded; read handoff and verify. Human reviews merges. No autonomous push, merge, commit, identity change, destructive git commands or sudo/system changes without explicit permission as applicable.
- Record each significant AI use (including review and rejected suggestions): actual date/time, TV1/TV2, tool/model as displayed or unknown, prompt summary, outputs/files, accepted portion, human changes, verification commands/exit codes, reviewer, commit/issue or pending. Use actual results, never invent. Add a session ID unique across tools; if concurrent, write separate sanitized docs/ai_logs/<session-id>.md and integrate into AI_USAGE.md serially, assign next unused entry ID during integration. Update TASKS, WORKLOG and HANDOFF at session end; record contributions as planned vs actual. No chain-of-thought, secrets, names/MSSV, unpublished original assignment or private code in public logs or public AI services.
- Keep A1 and A2 separate for data/config/results/LaTeX. Compare timings on same host and configuration, >=3 data sizes, >=5 valid repetitions per configuration. LaTeX generated content only from validated real results; human-reviewed observations only; never overwrite manual sections.
- No large datasets, venv, build outputs, private roster or private PDFs in Git. Respect LICENSE and verify third-party sources/licenses. End with tested commands, PASS/FAIL/SKIP, blockers, diff and next actions. Human owns final decisions and submission.

## Mandatory deliverable gates (v2)
Read README.md, CONTRIBUTIONS.md, WORKLOG.md, THIRD_PARTY.md and docs/REQUIREMENTS.md/RUNBOOK.md before editing. These files are pre-seeded, not optional. Preserve historical entries; update actual evidence after each task. Never label planned contributions as actual. README must give exact real commands and outputs for clean clone → setup → build → tests → datasets → separate A1/A2 runs → benchmark → statistics/plots → LaTeX. Mark each untested command or missing core BLOCKED/SKIP. At Phase A close, report docs/REQUIREMENTS.md evidence/status, including Git account separation and pending final items. Keep .gitignore reviewable; never globally hide CSV/JSON evidence. Preserve private roster offline.

## Điểm vào cho phiên tiếp theo

Bắt đầu ở root của repo. Codex, Claude Code và Antigravity đều đọc bộ file
nêu đầu tài liệu này cùng `docs/REQUIREMENTS.md` và mục mới nhất của `docs/HANDOFF.md`.
`CLAUDE.md` trỏ về đây. TV1/TV2 giao một task ID và phạm vi file cho mỗi phiên;
ghi claim trong `TASKS.md`. Mẫu và mã phiên thực tế ở `docs/ai_logs/`.
