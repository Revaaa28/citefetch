#!/usr/bin/env python3
"""Mini Challenge 4 entrypoint (the container's /app/app.py).

Grading contract (lablab AMD AI League, Mini Challenge 4): the judges run
    python3 /app/app.py --find-id find_03 --description "..." --url http://...
once per task, and this program must save /app/output/<find-id>_output.json
containing {"answer": "value only", "source_urls": ["http://..."]}. When no
answer can be verified it still saves {"answer": "", "source_urls": []}
(fail closed, never guess) — a missing file scores 0, an honest empty
answer is the designed fallback.

The retrieval itself is CiteFetch's agent (agent.answer_question): the
--description is the question, the --url is the page to answer it from.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

OUTPUT_DIR = "/app/output"


def _safe_find_id(raw):
    # The file name is the find-id verbatim; only path separators are unsafe.
    return raw.replace("/", "_").replace("\\", "_").strip() or "find"


def main(argv=None):
    parser = argparse.ArgumentParser(description="CiteFetch Mini Challenge 4 runner")
    parser.add_argument("--find-id", required=True)
    parser.add_argument("--description", default="")
    parser.add_argument("--url", default=None)
    args = parser.parse_args(argv)

    payload = {"answer": "", "source_urls": []}
    try:
        from agent import answer_question

        result = answer_question(args.description, args.url) or {}
        answer = result.get("answer", "") or ""
        source = result.get("source_url", "") or ""
        if answer:
            payload = {
                "answer": answer,
                "source_urls": [source] if source else [],
            }
    except Exception:
        payload = {"answer": "", "source_urls": []}  # fail closed, still save

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_path = os.path.join(OUTPUT_DIR, _safe_find_id(args.find_id) + "_output.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
