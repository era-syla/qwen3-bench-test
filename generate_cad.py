from __future__ import annotations

import argparse
import base64
import os
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from PIL import Image

MODEL = "qwen3.5-27b"
DASHSCOPE_BASE_URL = "https://dashscope-us.aliyuncs.com/compatible-mode/v1"
MAX_NEW_TOKENS = 2048
TEMPERATURE = 0.2
MAX_WORKERS = 4

PROMPT = """You are an expert CAD engineer and
3D modeling specialist with deep knowledge of
mechanical design, geometric modeling, and CadQuery.

Generate CadQuery Python code to create this 3D CAD model
based on the provided image.

Requirements:
- Use CadQuery syntax
- Create a variable called 'result' containing the final geometry
- Include all necessary imports
- Use parametric dimensions where appropriate
- The code must be executable and create valid solid geometry
- The last line must be: result = <your_final_geometry>
- Do NOT include show_object, exportStep, or any display/export calls
- ALWAYS use method chaining for Workplane operations — never call methods like moveTo, lineTo, close, extrude, box, circle etc. without capturing the return value. Every Workplane method returns a new object; chain them or reassign, like:
  result = (cq.Workplane()
      .moveTo(0, 0)
      .lineTo(10, 0)
      .close()
      .extrude(5))

Return ONLY the Python code, no explanations."""


def load_token() -> str:
    load_dotenv()
    token = os.environ.get("DASHSCOPE_API_KEY")
    if not token:
        raise EnvironmentError(
            "DASHSCOPE_API_KEY not set. Export it or add it to a .env file."
        )
    return token


def image_to_data_url(path_or_url: str) -> str:
    if path_or_url.startswith(("http://", "https://")):
        return path_or_url

    path = Path(path_or_url)
    if not path.exists():
        raise FileNotFoundError(f"Image not found: {path_or_url}")

    with Image.open(path) as img:
        fmt = img.format or "PNG"
    mime = {
        "JPEG": "image/jpeg",
        "PNG": "image/png",
        "WEBP": "image/webp",
        "GIF": "image/gif",
    }.get(fmt, "image/png")

    raw = path.read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:{mime};base64,{b64}"


def build_messages(image_data: str) -> list[dict]:
    return [
        {
            "role": "system",
            "content": PROMPT,
        },
        {
            "role": "user",
            "content": [
                {
                    "type": "image_url",
                    "image_url": {"url": image_data},
                },
                {
                    "type": "text",
                    "text": "Generate the CadQuery code for this 3D model.",
                },
            ],
        },
    ]


def call_model(token: str, messages: list[dict], model: str) -> str:
    client = OpenAI(api_key=token, base_url=DASHSCOPE_BASE_URL)
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        max_tokens=MAX_NEW_TOKENS,
        temperature=TEMPERATURE,
        top_p=0.8,
        presence_penalty=1.5,
        extra_body={"enable_thinking": False},
    )
    return response.choices[0].message.content


def extract_code(raw: str) -> str:
    raw = raw.strip()
    if raw.startswith("```"):
        lines = raw.splitlines()
        start = 1
        end = len(lines)
        if lines[-1].strip() == "```":
            end -= 1
        return "\n".join(lines[start:end]).strip()
    return raw


def process_image(image_path: str, output_dir: Path, token: str, model: str, skip_existing: bool = False, input_root: Path | None = None) -> tuple[str, bool, str]:
    """Process a single image. Returns (image_path, success, message)."""
    p = Path(image_path)
    if input_root is not None and p.is_relative_to(input_root):
        rel = p.relative_to(input_root)
        out_path = output_dir / rel.parent / f"{p.stem}.py"
    else:
        out_path = output_dir / f"{p.stem}.py"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if skip_existing and out_path.exists():
        return image_path, True, f"skipped (already exists)"

    try:
        image_data = image_to_data_url(image_path)
    except FileNotFoundError as e:
        return image_path, False, str(e)

    try:
        raw_output = call_model(token, build_messages(image_data), model)
    except Exception as e:
        return image_path, False, f"API error: {e}"

    code = extract_code(raw_output)
    out_path.write_text(code, encoding="utf-8")
    return image_path, True, str(out_path)


def collect_images(inputs: list[str]) -> list[str]:
    """Expand directories to image files; pass through file paths and URLs."""
    IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
    images = []
    for inp in inputs:
        if inp.startswith(("http://", "https://")):
            images.append(inp)
        else:
            p = Path(inp)
            if p.is_dir():
                images.extend(
                    str(f) for f in sorted(p.rglob("*")) if f.is_file() and f.suffix.lower() in IMAGE_EXTS
                )
            else:
                images.append(inp)
    return images


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate CadQuery code from images using Qwen3.5-9B via Together AI."
    )
    parser.add_argument(
        "images",
        nargs="+",
        help="Image file(s), URL(s), or directory of images.",
    )
    parser.add_argument(
        "--output-dir", "-o",
        help="Directory to save generated .py files (default: current directory).",
        default=".",
    )
    parser.add_argument(
        "--workers", "-w",
        type=int,
        default=MAX_WORKERS,
        help=f"Number of parallel workers (default: {MAX_WORKERS}).",
    )
    parser.add_argument(
        "--model",
        help=f"Model ID to use (default: {MODEL})",
        default=MODEL,
    )
    parser.add_argument(
        "--skip-existing",
        action="store_true",
        help="Skip images that already have a generated .py file in the output directory.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    try:
        token = load_token()
    except EnvironmentError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    images = collect_images(args.images)
    if not images:
        print("Error: no images found.", file=sys.stderr)
        sys.exit(1)

    # Determine a common input root for preserving subfolder structure
    input_root: Path | None = None
    if len(args.images) == 1:
        p = Path(args.images[0])
        if p.is_dir():
            input_root = p

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Processing {len(images)} image(s) with {args.workers} worker(s)...", file=sys.stderr)

    failed = []
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {
            executor.submit(process_image, img, output_dir, token, args.model, args.skip_existing, input_root): img
            for img in images
        }
        for future in as_completed(futures):
            img_path, success, message = future.result()
            name = Path(img_path).name if not img_path.startswith("http") else img_path
            if success:
                print(f"  [ok] {name} -> {message}", file=sys.stderr)
            else:
                print(f"  [fail] {name}: {message}", file=sys.stderr)
                failed.append(img_path)

    if failed:
        print(f"\n{len(failed)} failed.", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
