from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import torch  # noqa: E402
from peft import PeftModel  # noqa: E402
from transformers import AutoModelForCausalLM, AutoTokenizer  # noqa: E402

from ceval_eval.data import resolve_path  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Merge a LoRA adapter into its base model.")
    parser.add_argument("--base-model", default="models/Qwen2.5-0.5B-Instruct")
    parser.add_argument("--adapter-path", required=True)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()

    base_path = resolve_path(args.base_model)
    adapter_path = resolve_path(args.adapter_path)
    output_dir = resolve_path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    tokenizer = AutoTokenizer.from_pretrained(str(base_path), local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(
        str(base_path), torch_dtype=torch.float16, local_files_only=True
    )
    model = PeftModel.from_pretrained(model, str(adapter_path))
    model = model.merge_and_unload()
    model.save_pretrained(str(output_dir), safe_serialization=True)
    tokenizer.save_pretrained(str(output_dir))
    print(f"Merged {adapter_path} -> {output_dir}")


if __name__ == "__main__":
    main()
