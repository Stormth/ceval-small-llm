from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import torch  # noqa: E402
from peft import LoraConfig, get_peft_model  # noqa: E402
from transformers import (  # noqa: E402
    AutoModelForCausalLM,
    AutoTokenizer,
    Trainer,
    TrainingArguments,
)

from ceval_eval.data import read_jsonl, resolve_path  # noqa: E402
from ceval_eval.parsing import parse_answer  # noqa: E402
from ceval_eval.prompts import build_strict_prompt  # noqa: E402


class SftDataset(torch.utils.data.Dataset):
    def __init__(self, records: list[dict], tokenizer, max_length: int) -> None:
        self.samples = []
        eos = tokenizer.eos_token_id
        for record in records:
            prompt_ids = tokenizer(record["prompt"], add_special_tokens=False)["input_ids"]
            completion_ids = tokenizer(
                record["completion"], add_special_tokens=False
            )["input_ids"]
            if eos is not None:
                completion_ids = completion_ids + [eos]
            if len(prompt_ids) + len(completion_ids) > max_length:
                keep = max(max_length - len(completion_ids), 0)
                prompt_ids = prompt_ids[-keep:] if keep else []
                completion_ids = completion_ids[:max_length]
            input_ids = prompt_ids + completion_ids
            self.samples.append(
                {
                    "input_ids": input_ids,
                    "attention_mask": [1] * len(input_ids),
                    "labels": [-100] * len(prompt_ids) + completion_ids,
                }
            )

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, index: int) -> dict:
        return self.samples[index]


def make_collator(pad_token_id: int):
    def collate(batch: list[dict]) -> dict:
        max_len = max(len(item["input_ids"]) for item in batch)
        input_ids, attention_mask, labels = [], [], []
        for item in batch:
            pad = max_len - len(item["input_ids"])
            input_ids.append(item["input_ids"] + [pad_token_id] * pad)
            attention_mask.append(item["attention_mask"] + [0] * pad)
            labels.append(item["labels"] + [-100] * pad)
        return {
            "input_ids": torch.tensor(input_ids, dtype=torch.long),
            "attention_mask": torch.tensor(attention_mask, dtype=torch.long),
            "labels": torch.tensor(labels, dtype=torch.long),
        }

    return collate


def safe_copy(source: Path, target: Path) -> None:
    with source.open("rb") as src, target.open("wb") as dst:
        while True:
            chunk = src.read(1024 * 1024)
            if not chunk:
                break
            dst.write(chunk)


def evaluate_checkpoint(
    base_path: str,
    adapter_dir: Path,
    records: list[dict],
    system: str,
    batch_size: int = 16,
    max_new_tokens: int = 8,
) -> float:
    from peft import PeftModel

    device = "cuda" if torch.cuda.is_available() else "cpu"
    tokenizer = AutoTokenizer.from_pretrained(base_path, local_files_only=True)
    tokenizer.padding_side = "left"
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(
        base_path,
        torch_dtype=torch.bfloat16 if device == "cuda" else torch.float32,
        local_files_only=True,
    )
    model = PeftModel.from_pretrained(model, str(adapter_dir))
    model.to(device)
    model.eval()
    correct = 0
    with torch.inference_mode():
        for start in range(0, len(records), batch_size):
            batch = records[start : start + batch_size]
            chats = [
                tokenizer.apply_chat_template(
                    [
                        {"role": "system", "content": system},
                        {"role": "user", "content": build_strict_prompt(record)},
                    ],
                    tokenize=False,
                    add_generation_prompt=True,
                )
                for record in batch
            ]
            inputs = tokenizer(
                chats, return_tensors="pt", padding=True, truncation=True, max_length=1024
            ).to(device)
            generated = model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                do_sample=False,
                pad_token_id=tokenizer.pad_token_id,
                eos_token_id=tokenizer.eos_token_id,
            )
            new_tokens = generated[:, inputs["input_ids"].shape[1] :]
            texts = tokenizer.batch_decode(new_tokens, skip_special_tokens=True)
            for record, text in zip(batch, texts):
                if parse_answer(text) == record["answer"]:
                    correct += 1
    del model
    if device == "cuda":
        torch.cuda.empty_cache()
    return correct / len(records)


def main() -> None:
    parser = argparse.ArgumentParser(description="LoRA SFT for a single-subject expert.")
    parser.add_argument("--sft", default="data/synthetic/sft_train.jsonl")
    parser.add_argument("--subject", required=True, help="Expert name / output dir key")
    parser.add_argument("--train-subjects", default=None, help="Comma separated subjects to train on")
    parser.add_argument("--model-path", default="models/Qwen2.5-0.5B-Instruct")
    parser.add_argument("--output-dir", default=None)
    parser.add_argument("--max-length", type=int, default=512)
    parser.add_argument("--epochs", type=float, default=1.0)
    parser.add_argument("--max-steps", type=int, default=-1)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--grad-accum", type=int, default=2)
    parser.add_argument("--lr", type=float, default=2e-4)
    parser.add_argument("--lora-r", type=int, default=16)
    parser.add_argument("--lora-alpha", type=int, default=32)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--heldout", default="data/synthetic/heldout_balanced.jsonl")
    parser.add_argument("--eval-heldout-n", type=int, default=150)
    parser.add_argument("--select-best", action="store_true")
    parser.add_argument("--full-finetune", action="store_true")
    parser.add_argument("--system", default="你是一个严谨的中文考试答题助手。")
    args = parser.parse_args()

    output_dir = resolve_path(args.output_dir or f"outputs/experts/{args.subject}")
    output_dir.mkdir(parents=True, exist_ok=True)

    train_subjects = (
        {item.strip() for item in args.train_subjects.split(",")}
        if args.train_subjects
        else {args.subject}
    )
    records = read_jsonl(args.sft)
    records = [record for record in records if record.get("subject") in train_subjects]
    if not records:
        raise SystemExit(f"No SFT records for subjects={sorted(train_subjects)}")
    print(
        f"[{args.subject}] training records: {len(records)} from {sorted(train_subjects)}",
        flush=True,
    )

    tokenizer = AutoTokenizer.from_pretrained(args.model_path, local_files_only=True)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        args.model_path,
        torch_dtype=torch.bfloat16 if torch.cuda.is_available() else torch.float32,
        local_files_only=True,
    )
    model.config.use_cache = False
    if args.full_finetune:
        total = sum(parameter.numel() for parameter in model.parameters())
        print(f"[{args.subject}] full fine-tune, trainable params: {total:,}", flush=True)
    else:
        peft_config = LoraConfig(
            task_type="CAUSAL_LM",
            r=args.lora_r,
            lora_alpha=args.lora_alpha,
            lora_dropout=0.05,
            bias="none",
            target_modules=[
                "q_proj",
                "k_proj",
                "v_proj",
                "o_proj",
                "gate_proj",
                "up_proj",
                "down_proj",
            ],
        )
        model = get_peft_model(model, peft_config)
        model.print_trainable_parameters()
        model.enable_input_require_grads()

    dataset = SftDataset(records, tokenizer, args.max_length)
    training_args = TrainingArguments(
        output_dir=str(output_dir),
        per_device_train_batch_size=args.batch_size,
        gradient_accumulation_steps=args.grad_accum,
        learning_rate=args.lr,
        num_train_epochs=args.epochs,
        max_steps=args.max_steps,
        logging_steps=5,
        save_strategy="epoch" if args.select_best else "no",
        save_total_limit=None,
        bf16=torch.cuda.is_available(),
        gradient_checkpointing=True,
        optim="adafactor" if args.full_finetune else "adamw_torch",
        report_to="none",
        seed=args.seed,
        dataloader_num_workers=0,
        remove_unused_columns=False,
    )
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=dataset,
        data_collator=make_collator(tokenizer.pad_token_id),
    )
    trainer.train()

    model.save_pretrained(output_dir)
    tokenizer.save_pretrained(output_dir)

    selection: dict[str, float] = {}
    selected = "final"
    if args.select_best and not args.full_finetune:
        try:
            heldout = [
                record
                for record in read_jsonl(args.heldout)
                if record.get("subject") in train_subjects
            ][: args.eval_heldout_n]
            if heldout:
                checkpoints = sorted(
                    output_dir.glob("checkpoint-*"),
                    key=lambda path: int(path.name.split("-")[-1]),
                )
                best_name = None
                best_acc = -1.0
                for checkpoint in checkpoints:
                    accuracy = evaluate_checkpoint(
                        str(resolve_path(args.model_path)),
                        checkpoint,
                        heldout,
                        args.system,
                    )
                    selection[checkpoint.name] = accuracy
                    print(
                        f"[{args.subject}] {checkpoint.name} heldout_acc={accuracy:.3f}",
                        flush=True,
                    )
                    if accuracy > best_acc:
                        best_acc = accuracy
                        best_name = checkpoint.name
                final_acc = evaluate_checkpoint(
                    str(resolve_path(args.model_path)), output_dir, heldout, args.system
                )
                selection["final"] = final_acc
                print(
                    f"[{args.subject}] final heldout_acc={final_acc:.3f}", flush=True
                )
                if best_name is not None and best_acc > final_acc:
                    best_dir = output_dir / best_name
                    for source in best_dir.iterdir():
                        if source.is_file() and (
                            source.name.startswith("adapter_") or source.name == "README.md"
                        ):
                            safe_copy(source, output_dir / source.name)
                    selected = best_name
        except Exception as exc:
            selection = {"error": repr(exc)}
            print(f"[{args.subject}] selection failed: {exc!r}", flush=True)

    meta = {
        "subject": args.subject,
        "train_subjects": sorted(train_subjects),
        "base_model": str(resolve_path(args.model_path)),
        "n_train": len(records),
        "epochs": args.epochs,
        "max_steps": args.max_steps,
        "batch_size": args.batch_size,
        "grad_accum": args.grad_accum,
        "lr": args.lr,
        "lora_r": args.lora_r,
        "lora_alpha": args.lora_alpha,
        "max_length": args.max_length,
        "seed": args.seed,
        "global_step": trainer.state.global_step,
        "select_best": args.select_best,
        "full_finetune": args.full_finetune,
        "heldout_n": args.eval_heldout_n,
        "selection": selection,
        "selected": selected,
    }
    (output_dir / "train_meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"[{args.subject}] adapter saved -> {output_dir}", flush=True)


if __name__ == "__main__":
    main()
