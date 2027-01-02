#!/usr/bin/env python3
"""Historical prompt-based API runner. Does not execute upstream pipelines.

Supports any OpenAI-compatible endpoint (OpenAI, DeepSeek, OpenRouter, vLLM)
and optional deterministic verifier self-correction loops (`--verify-loop`).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from data.bundle import ARCHIVE, CURRENT, load_inputs  # noqa: E402
from polyformbench.prompts import PIPELINE_PROMPTS  # noqa: E402
from polyformbench.registry import PolymerRegistry  # noqa: E402
from polyformbench.schema import PaperExtraction  # noqa: E402
from polyformbench.verifier import verify_paper  # noqa: E402


def _strip_json_fences(raw: str) -> str:
    txt = raw.strip()
    m = re.search(r"```(?:json)?\s*([\[{].*[\]}])\s*```", txt, flags=re.DOTALL)
    return m.group(1).strip() if m else txt


def _call_openai_compat(
    base_url: str,
    api_key: str,
    model: str,
    system_prompt: str,
    user_content: str,
    temperature: float = 0.0,
) -> str:
    payload = {
        "model": model,
        "temperature": temperature,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
    }
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"]


def main() -> int:
    parser = argparse.ArgumentParser(description="Run an LLM extraction pipeline on frozen PolyFormBench papers.")
    parser.add_argument("--pipeline", required=True, choices=sorted(PIPELINE_PROMPTS.keys()))
    parser.add_argument("--model", required=True, help="Model name, e.g., gpt-4.1, deepseek-chat")
    parser.add_argument("--base-url", default=os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"))
    parser.add_argument("--api-key-env", default="OPENAI_API_KEY")
    parser.add_argument("--bundle", choices=[ARCHIVE, CURRENT], default=CURRENT)
    parser.add_argument("--papers-dir", type=Path, help="Optional directory matching the pinned bundle")
    parser.add_argument("--out-dir", required=True, type=Path)
    parser.add_argument("--verify-loop", type=int, default=0, help="Max deterministic verifier repair rounds (native only)")
    parser.add_argument("--limit", type=int, default=0, help="Optional max papers to process")
    args = parser.parse_args()

    api_key = os.environ.get(args.api_key_env, "")
    if not api_key:
        print(f"ERROR: Environment variable {args.api_key_env} is not set.", file=sys.stderr)
        return 1

    args.out_dir.mkdir(parents=True, exist_ok=True)
    papers = load_inputs(args.bundle)
    if args.papers_dir:
        for pid, expected in papers.items():
            if (args.papers_dir / f"{pid}.md").read_text(encoding="utf-8") != expected:
                parser.error(f"Input does not match {args.bundle} for {pid}")
    receipt = args.out_dir / "input_bundle.txt"
    if receipt.exists() and receipt.read_text().strip() != args.bundle:
        parser.error("Output directory belongs to a different bundle")
    if not receipt.exists() and any(args.out_dir.glob("PMC*.json")):
        parser.error("Cannot reuse unversioned cached results")
    receipt.write_text(args.bundle + "\n", encoding="utf-8")
    reg = PolymerRegistry()
    sys_prompt = PIPELINE_PROMPTS[args.pipeline]

    pids = list(papers)[: args.limit] if args.limit > 0 else list(papers)
    for pid in pids:
        out_file = args.out_dir / f"{pid}.json"
        if out_file.exists():
            print(f"CACHED {pid}")
            continue

        t0 = time.time()
        text = papers[pid]
        raw = _call_openai_compat(args.base_url, api_key, args.model, sys_prompt, text)
        parsed_txt = _strip_json_fences(raw)

        if args.pipeline == "native" and args.verify_loop > 0:
            for round_idx in range(args.verify_loop):
                try:
                    obj = PaperExtraction.model_validate_json(parsed_txt)
                    rep = verify_paper(obj, registry=reg)
                    if rep.passed:
                        break
                    diag = "\n".join(f"- [{e.rule_id}] {e.path}: {e.message}" for e in rep.errors)
                except Exception as exc:
                    diag = f"- [SCHEMA_PARSE_ERROR] {exc}"
                repair_msg = (
                    f"Your previous JSON failed deterministic PolyFormBench verification:\n{diag}\n\n"
                    f"Fix ONLY the invalid fields using the paper text and return the corrected JSON.\n\n"
                    f"Previous JSON:\n{parsed_txt}\n\nPaper text:\n{text}"
                )
                raw = _call_openai_compat(args.base_url, api_key, args.model, sys_prompt, repair_msg)
                parsed_txt = _strip_json_fences(raw)

        out_file.write_text(parsed_txt, encoding="utf-8")
        print(f"DONE {pid} ({args.pipeline}/{args.model}) in {time.time() - t0:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
