from pathlib import Path
import re
import shutil
import time
from google import genai
from google.genai import errors, types
import tools

client = genai.Client()

DEFAULT_OUT = Path("data/cleaned_output.csv")
MODELS = ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite", "gemini-2.5-flash"]


def _parse_retry_seconds(exc: Exception, default: int = 60) -> int:
    msg = str(exc)
    match = re.search(r"retry in ([0-9]+(?:\.[0-9]+)?)s", msg, re.IGNORECASE)
    if match:
        return int(float(match.group(1))) + 3
    return default


def run_agent(goal: str, csv_path: str, export_path: str = "data/cleaned_output.csv"):
    target_out = Path(export_path)
    target_out.parent.mkdir(parents=True, exist_ok=True)

    # Clear stale default output before starting so a previous table never leaks
    if DEFAULT_OUT.exists() and target_out.resolve() != DEFAULT_OUT.resolve():
        DEFAULT_OUT.unlink()

    full_goal = (
        f"{goal}\n"
        f"Source file: {csv_path}\n"
        f"Export path: {target_out.as_posix()}"
    )
    print(f"Starting Stage 3 Agent...\nGoal: {full_goal}\n" + "-" * 50)

    response = None
    for model_name in MODELS:
        for attempt in range(4):
            try:
                chat = client.chats.create(
                    model=model_name,
                    config=types.GenerateContentConfig(
                        tools=[tools.inspect_csv, tools.run_python, tools.export_bi_summary],
                        system_instruction=(
                            "You are a data analytics agent. Always follow this order:\n"
                            "1. Call inspect_csv first to see columns, types, and nulls.\n"
                            "2. Call run_python to clean data, standardize dates, remove duplicates, and verify results.\n"
                            "3. If run_python returns an error, fix the code and retry.\n"
                            "4. Once verified clean, call export_bi_summary and pass the exact Export path "
                            "from the prompt as its output path."
                        ),
                    ),
                )
                response = chat.send_message(full_goal)
                break
            except errors.ClientError as exc:
                if exc.code == 429 and attempt < 3:
                    wait = _parse_retry_seconds(exc, default=62)
                    print(f"[429] Quota hit on {model_name}. Sleeping {wait}s...")
                    time.sleep(wait)
                    continue
                raise
            except errors.ServerError as exc:
                if exc.code == 503 and attempt < 3:
                    wait = 2 ** (attempt + 1)
                    print(f"[503] {model_name} busy. Retrying in {wait}s...")
                    time.sleep(wait)
                    continue
                print(f"[503] Switching off {model_name}...")
                break
        if response is not None:
            break

    if response is None:
        raise RuntimeError(f"All models failed for {csv_path}")

    print("\n" + "-" * 50)
    print("Agent Final Report:\n", response.text)

    if not target_out.exists() and DEFAULT_OUT.exists():
        shutil.move(str(DEFAULT_OUT), str(target_out))
        print(f"Moved fallback output -> {target_out}")
        