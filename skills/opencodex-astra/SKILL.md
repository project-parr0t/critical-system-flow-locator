---
name: opencodex-astra
description: >-
  Consult, review with, or collaborate with the local astra (gpt-6.3-astra) model
  via an OpenCodex / OpenAI-compatible HTTP proxy server (default 127.0.0.1:10100).
  Use whenever the user mentions astra, gpt-6-astra, gpt-6.3-astra, or opencodex review.
---

# OpenCodex Astra Collaboration Skill

Use this skill whenever the user asks to consult, review with, critique, or generate narrative/design/balance content with the **`astra`** (`gpt-6.3-astra`) model.

## Critical Connection Rules

1. **Do NOT spawn the `ocx` CLI daemon yourself.** Query the running OpenCodex HTTP proxy server directly.
2. **Endpoint**: Defaults to `http://127.0.0.1:10100/v1/chat/completions` (overridable via `--url` or `OPENCODEX_ASTRA_URL`). To inspect available models, query `GET <base_url>/v1/models`.
3. **Model ID**: Defaults to `"gpt-6.3-astra"` (overridable via `--model` or `OPENCODEX_ASTRA_MODEL`).
4. **Sandbox Rule**: HTTP requests to `127.0.0.1:10100` (or an external proxy host) typically require network/localhost access outside a restricted terminal sandbox. Write prompt/script inputs inside `<Artifact Directory Path>/scratch/` in sandboxed mode, and run **only** the HTTP script call with `BypassSandbox: true` when the sandbox blocks localhost/network sockets (set `NotificationTimeoutSeconds: 180` for longer reasoning calls).

## Quick Usage (Helper Script)

Resolve `<SKILL_DIR>` to the directory containing this `SKILL.md` file, and invoke the bundled helper script at [ask_astra.py](./scripts/ask_astra.py):

**POSIX (`bash` / `zsh`)**:
```bash
python3 "<SKILL_DIR>/scripts/ask_astra.py" \
  --system "You are a technical, narrative, and UI/UX reviewer." \
  --prompt-file "<scratch>/prompt.txt" \
  --out "<scratch>/response.md" \
  --effort medium
```

**Windows (`PowerShell`)**:
```powershell
python "<SKILL_DIR>/scripts/ask_astra.py" `
  --system "You are a technical, narrative, and UI/UX reviewer." `
  --prompt-file "<scratch>/prompt.txt" `
  --out "<scratch>/response.md" `
  --effort medium
```

### Arguments & Environment Overrides
- `--url`: Endpoint URL (defaults to `OPENCODEX_ASTRA_URL` or `http://127.0.0.1:10100/v1/chat/completions`)
- `--model`: Model identifier (defaults to `OPENCODEX_ASTRA_MODEL` or `gpt-6.3-astra`)
- `--api-key`: Optional Bearer token (defaults to `OPENCODEX_ASTRA_API_KEY` if set)
- `--system` or `--system-file`: Optional system prompt string or UTF-8 file path
- `--prompt` or `--prompt-file`: User prompt string or UTF-8 file path
- `--image`: Repeatable PNG/JPG/WEBP path for native multimodal vision input. **Mandatory for all art, sprite, and UI visual reviews** so the target model inspects the actual pixels directly rather than relying on the wrapper model.
- `--agent`: Optional caller worker name recorded in the audit log
- `--out`: Output UTF-8 markdown file path (also prints `RECEIPT=<8-hex>` and usage summary to stdout)
- `--audit-log`: Audit JSONL path (defaults to `OPENCODEX_ASTRA_AUDIT_LOG` or `<SKILL_DIR>/ask_astra_audit.log`)
- `--effort`: `low` | `medium` (default) | `high`
- `--max-tokens`: Defaults to `12000`
- `--timeout`: Socket timeout in seconds (defaults to `300`)

## Thin-Relay & Audit Receipt Verification
- Every `astra-*` worker MUST act strictly as a **thin I/O relay** into `ask_astra.py` (never analyze code or images solo on the wrapper model when an Astra review is requested).
- Every genuine `ask_astra.py` HTTP 200 call appends a JSONL entry with `receipt`, `agent`, `model`, `effort`, `images`, `chars`, `usage`, and `out` to `<SKILL_DIR>/ask_astra_audit.log` (or the configured `--audit-log` / `OPENCODEX_ASTRA_AUDIT_LOG` path).
- Confirm `OK RECEIPT=<8-hex> model=... images=<N> ...` in stdout, read the generated `--out` file via `read_file`, and report `RECEIPT=<8-hex>` alongside `--out` so the coordinator can verify the call against the audit log.
