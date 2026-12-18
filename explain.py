"""cpp-ascii-explainer: explain a C++ file with ASCII diagrams using NVIDIA.

Usage:
    python explain.py path/to/file.cpp
    python explain.py path/to/file.cpp --focus display
    python explain.py path/to/file.cpp --insert
    python explain.py path/to/file.cpp --out explanation.txt
"""

import argparse
import os
import re
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import APIConnectionError, APIStatusError, AuthenticationError, OpenAI
from openai import RateLimitError

MODEL = "nvidia/nemotron-3.5-bolt-e4b"
BASE_URL = "https://integrate.api.nvidia.com/v1"
load_dotenv(Path(__file__).parent / ".env")
PROMPT_FILE = Path(__file__).parent / "prompts" / "system_prompt.md"
COMMENT_RE = re.compile(r"/\*.*?\*/", re.DOTALL)


def build_user_message(source: str, filename: str, focus: str | None) -> str:
    numbered = "\n".join(
        f"{i:4d}| {line}" for i, line in enumerate(source.splitlines(), start=1)
    )
    ask = f"Explain `{focus}` in this file." if focus else "Explain this file."
    return f"{ask}\n\nFile: {filename}\n\n```cpp\n{numbered}\n```"


def explain(source: str, filename: str, focus: str | None) -> str:
    api_key = os.environ.get("NVIDIA_API_KEY", "").strip()
    if api_key.lower().startswith("bearer "):
        api_key = api_key[7:].strip()
    if not api_key:
        sys.exit("Error: set the NVIDIA_API_KEY environment variable.")

    client = OpenAI(
        api_key=api_key,
        base_url=BASE_URL,
    )
    system_prompt = PROMPT_FILE.read_text(encoding="utf-8")

    stream = client.chat.completions.create(
        model=os.environ.get("NVIDIA_MODEL", MODEL),
        max_tokens=8192,
        temperature=0,
        seed=42,
        stream=True,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": build_user_message(source, filename, focus)},
        ],
    )
    answer_parts = []
    finish_reason = None
    for chunk in stream:
        if not chunk.choices:
            continue
        choice = chunk.choices[0]
        if choice.delta.content:
            answer_parts.append(choice.delta.content)
            print(choice.delta.content, end="", flush=True)
        if choice.finish_reason:
            finish_reason = choice.finish_reason
    print()

    if finish_reason == "length":
        print("Warning: the answer was cut off (max_tokens).", file=sys.stderr)

    return "".join(answer_parts)


def insert_comment(path: Path, source: str, answer: str) -> None:
    match = COMMENT_RE.search(answer)
    if not match:
        sys.exit("Error: no /* ... */ block found in the answer; file not changed.")
    path.write_text(match.group(0) + "\n\n" + source, encoding="utf-8")
    print(f"Inserted the comment at the top of {path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Explain a C++ file with ASCII diagrams, as a /* */ comment."
    )
    parser.add_argument("file", type=Path, help="the C++ file to explain")
    parser.add_argument("--focus", help="a function or class to focus on")
    parser.add_argument(
        "--insert", action="store_true", help="put the comment at the top of the file"
    )
    parser.add_argument("--out", type=Path, help="also save the answer to this file")
    args = parser.parse_args()

    if not args.file.is_file():
        sys.exit(f"Error: file not found: {args.file}")
    source = args.file.read_text(encoding="utf-8")

    try:
        answer = explain(source, args.file.name, args.focus)
    except AuthenticationError:
        sys.exit("Error: NVIDIA API authentication failed. Check NVIDIA_API_KEY.")
    except RateLimitError:
        sys.exit("Error: rate limited. Wait a moment and try again.")
    except APIStatusError as e:
        sys.exit(f"API error {e.status_code}: {e.message}")
    except APIConnectionError:
        sys.exit("Error: could not reach the API. Check your internet connection.")

    if args.out:
        args.out.write_text(answer, encoding="utf-8")
        print(f"Saved to {args.out}")
    if args.insert:
        insert_comment(args.file, source, answer)


if __name__ == "__main__":
    main()
