# Group 89 — setup in 3 steps

1. Extract these files into the root of the existing repo (check before overwriting anything). Keep the separate internal plan with roster outside the public repo/agent workspace. No original unpublished assignment or private info in agent prompts.
2. Open the repo in your preferred agent. Send the entire BOOTSTRAP_PROMPT.md or instruct it to read that file and execute it. Use one bootstrap agent tonight. Every later Codex/Claude Code/Antigravity session explicitly reads AGENTS.md, PROJECT_PLAN_AGENT.md, TASKS.md, AI_USAGE.md and docs/HANDOFF.md before accepting a task; do not rely on automatic instruction discovery.
3. After review, commit with your own account; do not commit venv, large data, build artifacts or private info. Each member uses separate Git account and meaningful commits. Agent sets up everything else; actual environment setup, downloads and benchmark are not included in this bundle.

Suggested environment: Linux/WSL2 or Rocky Linux benchmark host; C++17 + OpenMP, CMake/CTest, Git, Python3/venv and packages in prompt, XeLaTeX/latexmk/Beamer. No Docker, MPI, CUDA required. Agent audits and proposes OS-specific install commands; no sudo until approved. See DATASETS.md for all sources and sizes. See TASKS.md for division and deadlines. See plan for full requirements, interfaces and acceptance tests.

## V2 update
This archive supersedes the earlier bootstrap ZIP and includes initial README, CONTRIBUTIONS, WORKLOG, THIRD_PARTY, .gitignore and requirements/runbook/design/PCAM/experiment templates. If earlier files are already modified, merge selectively; never overwrite log entries, README work or teammate changes. Before running the prompt, read docs/REQUIREMENTS.md; after running, review all statuses and exact commands in README/RUNBOOK. Private roster/plan stays outside public repo and agent context. Use BOOTSTRAP_PROMPT.md as the single final prompt.

## Sau phiên Phase A

Bản làm việc của bộ V2 nằm ở root. Thư mục nguồn local `GROUP89_BOOTSTRAP_V2/`
được giữ để đối chiếu. Bắt đầu phiên tiếp theo từ mục mới nhất trong
[HANDOFF](docs/HANDOFF.md), chọn task ID với TV1/TV2 và chạy lệnh phù hợp trong
[RUNBOOK](docs/RUNBOOK.md). `BOOTSTRAP_PROMPT.md` lưu yêu cầu Phase A gốc.
