from __future__ import annotations

import argparse
import hashlib
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ceval_eval.config import get, load_config  # noqa: E402
from ceval_eval.data import append_jsonl, read_jsonl  # noqa: E402
from ceval_eval.model_runner import build_runner  # noqa: E402
from ceval_eval.parsing import parse_answer  # noqa: E402

_FULLWIDTH = str.maketrans({"Ａ": "A", "Ｂ": "B", "Ｃ": "C", "Ｄ": "D", "：": ":"})
_OPTION_RE = {
    letter: re.compile(rf"^[\s>*\-]*{letter}\s*[.、:：]\s*([^\n]+)", re.MULTILINE)
    for letter in "ABCD"
}
_QUESTION_RE = re.compile(r"题目\s*[:：]\s*([^\n]+)")
_ANSWER_RE = re.compile(r"答案\s*[:：]?\s*([ABCD])\b")
_EXPLANATION_RE = re.compile(r"解析\s*[:：]\s*(.*)", re.DOTALL)


def normalize_question(text: str) -> str:
    return re.sub(r"[\s，。、；：？！,.;:?!“”\"'（）()]+", "", text).lower()


def parse_mcq(text: str) -> dict | None:
    if not text:
        return None
    normalized = text.translate(_FULLWIDTH)
    question_match = _QUESTION_RE.search(normalized)
    if not question_match:
        return None
    options = {}
    for letter, pattern in _OPTION_RE.items():
        match = pattern.search(normalized)
        if not match:
            return None
        options[letter] = match.group(1).strip()
    if len(set(options.values())) < len(options):
        return None
    answer_match = _ANSWER_RE.search(normalized)
    if not answer_match:
        return None
    explanation_match = _EXPLANATION_RE.search(normalized)
    explanation = explanation_match.group(1).strip() if explanation_match else ""
    return {
        "question": question_match.group(1).strip(),
        "options": options,
        "answer": answer_match.group(1),
        "explanation": explanation[:1000],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Synthesize domain MCQs with a local teacher model.")
    parser.add_argument("--config", default="configs/synth.yaml")
    parser.add_argument("--subject", required=True)
    parser.add_argument("--num", type=int, required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--model-path", default=None)
    parser.add_argument("--device", default=None)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--max-attempts-factor", type=int, default=4)
    parser.add_argument("--verify", action="store_true", help="Teacher self-check answers")
    parser.add_argument("--verify-temperature", type=float, default=0.2)
    args = parser.parse_args()

    config = load_config(args.config)
    subjects = config.get("subjects", {})
    if args.subject not in subjects:
        raise SystemExit(f"Unknown subject: {args.subject}")
    subject_cfg = subjects[args.subject]
    topics = list(subject_cfg.get("topics", []))
    if not topics:
        raise SystemExit(f"No topics configured for {args.subject}")
    subject_cn = subject_cfg.get("name_cn", args.subject)

    if args.model_path:
        config.setdefault("model", {})["name_or_path"] = args.model_path
        config["model"]["local_path"] = args.model_path
    if args.device:
        config.setdefault("model", {})["device"] = args.device
    config.setdefault("runtime", {})["mock"] = False

    output_path = Path(args.output)
    records = read_jsonl(output_path) if output_path.exists() else []
    if len(records) >= args.num:
        print(f"[{args.subject}] already has {len(records)} records >= {args.num}; nothing to do")
        return
    seen = {normalize_question(row["question"]) for row in records}
    print(f"[{args.subject}] resuming with {len(records)} existing records", flush=True)

    runner = build_runner(config)
    system = str(get(config, "prompt.system", ""))
    template = str(get(config, "prompt.instruction", ""))
    gen_cfg = dict(config.get("generation", {}))
    source_model = getattr(runner, "model_name", "unknown")
    difficulties = list(config.get("difficulties") or ["中等"])
    num_difficulties = len(difficulties)
    verify_system = "你是一个严谨的中文考试阅卷专家，只输出答案字母。"
    verify_template = (
        "请作答下面的{subject_cn}单项选择题，只输出一个选项字母（A/B/C/D），不要输出其他内容。\n"
        "题目：{question}\nA. {A}\nB. {B}\nC. {C}\nD. {D}\n答案："
    )
    verify_failures = 0

    count = len(records)
    target = args.num
    batch = max(1, args.batch_size)
    attempts = 0
    max_attempts = max(target * args.max_attempts_factor, batch * 4)
    start = count
    parsed_failures = 0
    duplicates = 0

    while count < target and attempts < max_attempts:
        prompts = []
        metas = []
        for offset in range(batch):
            index = start + offset
            difficulty = difficulties[index % num_difficulties]
            topic = topics[(index // num_difficulties) % len(topics)]
            variant = index // (len(topics) * num_difficulties) + 1
            prompts.append(
                template.format(
                    topic=topic,
                    subject_cn=subject_cn,
                    variant=variant,
                    difficulty=difficulty,
                )
            )
            metas.append((topic, variant, difficulty))
        outputs = runner.generate(prompts, system, gen_cfg, 1)

        candidates = []
        for prompt, (topic, variant, difficulty), sample in zip(prompts, metas, outputs):
            text = sample[0]["text"]
            parsed = parse_mcq(text)
            if parsed is None:
                parsed_failures += 1
                continue
            key = normalize_question(parsed["question"])
            if key in seen:
                duplicates += 1
                continue
            candidates.append((prompt, topic, variant, difficulty, parsed, text, key))

        if args.verify and candidates:
            verify_prompts = [
                verify_template.format(
                    subject_cn=subject_cn,
                    question=parsed["question"],
                    **parsed["options"],
                )
                for (_, _, _, _, parsed, _, _) in candidates
            ]
            verify_cfg = dict(gen_cfg)
            verify_cfg["do_sample"] = True
            verify_cfg["temperature"] = args.verify_temperature
            verify_cfg["max_new_tokens"] = 16
            verify_outputs = runner.generate(verify_prompts, verify_system, verify_cfg, 1)
            kept = []
            for candidate, sample in zip(candidates, verify_outputs):
                verdict = parse_answer(sample[0]["text"])
                if verdict == candidate[4]["answer"]:
                    kept.append(candidate)
                else:
                    verify_failures += 1
            candidates = kept

        for prompt, topic, variant, difficulty, parsed, text, key in candidates:
            if key in seen:
                duplicates += 1
                continue
            seen.add(key)
            record = {
                "sample_id": f"synthetic:{args.subject}:{count:05d}",
                "subject": args.subject,
                "subject_cn": subject_cn,
                "split": "synthetic",
                "question": parsed["question"],
                "options": parsed["options"],
                "answer": parsed["answer"],
                "explanation": parsed["explanation"],
                "topic": topic,
                "variant": variant,
                "difficulty": difficulty,
                "source_model": source_model,
                "temperature": gen_cfg.get("temperature"),
                "prompt": prompt,
                "raw_output": text,
                "question_sha1": hashlib.sha1(key.encode("utf-8")).hexdigest(),
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
            append_jsonl(output_path, record)
            records.append(record)
            count += 1
            if count >= target:
                break
        start += batch
        attempts += batch
        print(
            f"[{args.subject}] {count}/{target} valid | "
            f"parsed_failures={parsed_failures} duplicates={duplicates} "
            f"verify_failures={verify_failures}",
            flush=True,
        )

    if count < target:
        print(
            f"[{args.subject}] WARNING: only {count}/{target} after {attempts} attempts",
            flush=True,
        )
    else:
        print(f"[{args.subject}] done: {count} records -> {output_path}", flush=True)


if __name__ == "__main__":
    main()
