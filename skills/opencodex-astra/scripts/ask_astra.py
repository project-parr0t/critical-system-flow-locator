#!/usr/bin/env python3
from __future__ import annotations

import argparse
import base64
import datetime
import hashlib
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

DEFAULT_URL = os.environ.get("OPENCODEX_ASTRA_URL", "http://127.0.0.1:10100/v1/chat/completions")
DEFAULT_MODEL = os.environ.get("OPENCODEX_ASTRA_MODEL", "gpt-6.3-astra")
DEFAULT_API_KEY = os.environ.get("OPENCODEX_ASTRA_API_KEY", "")
DEFAULT_AUDIT_LOG = os.environ.get(
    "OPENCODEX_ASTRA_AUDIT_LOG",
    str(Path(__file__).resolve().parent.parent / "ask_astra_audit.log"),
)

MIME_BY_SUFFIX = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
}


def build_user_content(prompt_text: str, image_paths: list[Path]):
    if not image_paths:
        return prompt_text

    parts: list[dict] = [{"type": "text", "text": prompt_text}]
    for img_path in image_paths:
        if not img_path.is_file():
            raise FileNotFoundError(f"Image file not found: {img_path}")
        mime = MIME_BY_SUFFIX.get(img_path.suffix.lower())
        if not mime:
            raise ValueError(f"Unsupported image extension '{img_path.suffix}' for {img_path}")
        b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
        parts.append({"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}})
    return parts


def main() -> int:
    parser = argparse.ArgumentParser(description="Query OpenCodex / OpenAI-compatible gpt-6.3-astra HTTP API")
    parser.add_argument("--url", default=DEFAULT_URL)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--api-key", default=DEFAULT_API_KEY, help="Optional Bearer token (or OPENCODEX_ASTRA_API_KEY)")
    parser.add_argument("--system", default="")
    parser.add_argument("--system-file", default="")
    parser.add_argument("--prompt", default="")
    parser.add_argument("--prompt-file", default="")
    parser.add_argument(
        "--image",
        action="append",
        default=[],
        help="Repeatable path to PNG/JPG/WEBP image for multimodal vision review",
    )
    parser.add_argument("--agent", default="", help="Calling agent/worker name for audit logging")
    parser.add_argument("--out", required=True)
    parser.add_argument("--audit-log", default=DEFAULT_AUDIT_LOG, help="Path to JSONL audit log")
    parser.add_argument("--effort", default="medium", choices=["low", "medium", "high"])
    parser.add_argument("--max-tokens", type=int, default=12000)
    parser.add_argument("--timeout", type=int, default=300)
    args = parser.parse_args()

    system_text = args.system
    if args.system_file:
        system_text = Path(args.system_file).read_text(encoding="utf-8")

    prompt_text = args.prompt
    if args.prompt_file:
        prompt_text = Path(args.prompt_file).read_text(encoding="utf-8")

    if not prompt_text.strip():
        print("Error: empty prompt", file=sys.stderr)
        return 1

    image_paths = [Path(p) for p in (args.image or []) if p and p.strip()]
    try:
        user_content = build_user_content(prompt_text, image_paths)
    except Exception as e:
        print(f"Image error: {e}", file=sys.stderr)
        return 1

    messages = []
    if system_text.strip():
        messages.append({"role": "system", "content": system_text})
    messages.append({"role": "user", "content": user_content})

    payload = {
        "model": args.model,
        "messages": messages,
        "reasoning_effort": args.effort,
        "max_tokens": args.max_tokens,
    }

    headers = {"Content-Type": "application/json; charset=utf-8"}
    if args.api_key and args.api_key.strip():
        headers["Authorization"] = f"Bearer {args.api_key.strip()}"

    req = urllib.request.Request(
        args.url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers=headers,
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=args.timeout) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        print(f"HTTP {e.code}: {e.read().decode('utf-8', errors='replace')}", file=sys.stderr)
        return 2
    except Exception as e:
        print(f"Request failed: {e}", file=sys.stderr)
        return 3

    choices = body.get("choices") or []
    content = ""
    if choices:
        msg = choices[0].get("message") or {}
        content = msg.get("content") or ""

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(content, encoding="utf-8")

    usage = body.get("usage") or {}
    utc_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    receipt_seed = f"{utc_iso}|{out_path}|{len(content)}|{json.dumps(usage, sort_keys=True)}"
    receipt_id = hashlib.sha256(receipt_seed.encode("utf-8")).hexdigest()[:8]

    audit_entry = {
        "ts": utc_iso,
        "receipt": receipt_id,
        "agent": args.agent,
        "model": body.get("model", args.model),
        "effort": args.effort,
        "images": [str(p) for p in image_paths],
        "chars": len(content),
        "usage": usage,
        "out": str(out_path),
    }
    try:
        audit_log_path = Path(args.audit_log)
        audit_log_path.parent.mkdir(parents=True, exist_ok=True)
        with audit_log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(audit_entry, ensure_ascii=False) + "\n")
    except Exception as e:
        print(f"Warning: failed to write audit log: {e}", file=sys.stderr)

    print(
        f"OK RECEIPT={receipt_id} model={body.get('model', args.model)} "
        f"images={len(image_paths)} chars={len(content)} usage={usage} out={out_path}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
