# Laptop A2A · Four-agent project reviews

This small coordinator lets three assistants independently assess a task and gives a fourth the job of reconciling their findings. You decide which changes to apply. It uses Python 3.10 or later and the standard library. The optional vendor CLIs are separate installations.

## First run in Windows PowerShell

Extract the entire folder to a private, writable directory outside your repository. Open PowerShell in that folder. Use `py` in place of `python` if your launcher requires it.

```powershell
python --version
python -I team.py demo
python -I test_team.py -v
```

The example is a tiny ranking-metric lesson for a machine learning lab. The demo uses actual local HTTP and fixed responses. The tests use no vendor accounts. In the subprocess test, “live” indicates the subprocess path with local test doubles. Read the generated `review-*.json` as plain text.

## Connect your accounts

1. Follow [SETUP.md](SETUP.md) for CLI installation, authentication and optional project skills. Use one trusted Windows user profile or a separate WSL environment. Avoid personal profiles with powerful plugins, hooks or preapproved tools.
2. Run `python -I team.py doctor`. Confirm all four executable paths are the ones you installed. This checks paths only. It does not test login or CLI compatibility. Native Windows uses .exe programs or a standard npm Codex installation with Node. Other script wrappers are intentionally skipped. If needed, install native CLIs or use Linux versions inside WSL.
3. Read `example.md`. When ready to use all four accounts, run the following. This can consume plan quota or incur charges. The three reviews are forwarded to Codex with the original brief.

```powershell
python -I team.py review .\example.md --live
```

## Use one of your own projects

Create a UTF-8 Markdown or text brief. Include the goal, constraints, a small relevant excerpt, and a measurable test. Alternatively, let the local preparation command concatenate only selected files into a draft. Replace this sample file path with yours.

```powershell
python -I team.py prepare --goal "Check ranking math and propose tests" "C:\Projects\MyLab\metrics.py"
```

The draft stays local until you send it. Open the printed filename, remove secrets, identifiers, private data and anything you cannot share with all four providers. The tool checks extensions and size but cannot recognize every secret. You can save the reviewed text as `brief.md`. Keep each brief under 10,000 UTF-8 bytes.

```powershell
python -I team.py review .\brief.md --live
```

Review the `plan` and `peer_reports` in the result file. Read them as suggestions. Verify evidence before accepting commands or changes. To implement, run the next commands from a trusted Git repository with a committed starting point. Choose a fresh branch and directory.

```powershell
git worktree add -b feature/ranking-tests ..\ranking-tests HEAD
Set-Location ..\ranking-tests
codex
```

Give Codex just the task you approved. For example, “Implement nDCG@3 in metrics.py and tests in test_metrics.py only. Use the existing test framework. Show the diff and actual test output. Stop before committing or pushing.” Check `git status --short` and `git diff` and inspect new files. A Git worktree isolates changes, not processes. Do not treat one as a security sandbox.

## What travels where

- Your laptop starts three temporary loopback adapters for Claude Code, Grok Build and Google Antigravity. Each gets one copy of the brief. No repository directory is passed to the CLIs.
- The Python coordinator fetches each Agent Card at `/.well-known/agent-card.json`, checks its endpoint and sends an authenticated A2A 1.0 JSON-RPC `SendMessage`. Each adapter invokes a CLI and returns a direct message. The adapters share a context ID. The orchestrator explicitly forwards the content.
- Only after all three succeed does the coordinator spin up a fourth adapter for Codex. The result is a plan plus three individual reports. A CLI error or timeout stops synthesis. A plausible but unhelpful answer can still pass the transport checks.
- The starter implements a single text exchange per adapter. It does not expose persistent public agents or implement task polling, streaming, cancellation or the full A2A specification. A2A skills in the card advertise roles. Optional SKILL.md files guide interactive project sessions. To change the workers’ shared instructions or roles, review the constants GUARD and ROLES in team.py.
- Every adapter uses its own random bearer credential kept in memory. Listeners accept only loopback traffic for this single run. Local HTTP is unencrypted. Do not expose or tunnel these endpoints. Production services should use the official SDK, TLS, scoped identities, authorization, budget controls and an audit trail.

## Boundaries and troubleshooting

All live models use your configured services. Local orchestration does not mean offline inference. Grok receives the brief on the command line and can save the session. Your OS, monitoring software and providers may retain inputs. Output files in this folder contain sensitive material if you provided any. The CLIs run as your OS user in fresh temporary directories and inherit parts of your environment and account settings. CLI controls are not a hard sandbox. Use a clean, restricted profile or disposable VM for stronger boundaries.

Grok uses dontAsk, Claude uses restricted mode and no built-in tools, Antigravity uses plan mode, and Codex uses read-only mode. CLI versions and account policies vary. Check the linked vendor docs if a command fails. Do not fix a permissions error by disabling approvals. A worker has 240 seconds and a 20 KB response limit. No automatic retries are made. A timed-out CLI may leave descendants, so check your running processes before retrying. Successful runs may use multiple model calls per CLI.

## Technical references

[A2A protocol](https://a2a-protocol.org/latest/specification/) · [Official Python SDK](https://github.com/a2aproject/a2a-python) · [Codex automation](https://developers.openai.com/codex/noninteractive/) · [Claude CLI](https://code.claude.com/docs/en/cli-reference) · [Grok headless mode](https://docs.grok.com/build/cli/headless-scripting) · [Antigravity headless mode](https://antigravity.google/docs/cli/headless/)
