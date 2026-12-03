from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ceval_eval.data import read_jsonl, resolve_path, write_jsonl  # noqa: E402
from ceval_eval.model_runner import build_runner  # noqa: E402
from ceval_eval.parsing import parse_answer  # noqa: E402
from ceval_eval.prompts import format_options  # noqa: E402


def normalize(text: str) -> str:
    return re.sub(r"[\s，。、；：？！,.;:?!“”\"'（）()]+", "", str(text)).lower()


def tokenize(text: str) -> list[str]:
    normalized = normalize(text)
    if len(normalized) <= 2:
        return [normalized] if normalized else []
    return [normalized[index : index + 2] for index in range(len(normalized) - 1)]


class BM25:
    def __init__(self, documents: list[str], k1: float = 1.5, b: float = 0.75) -> None:
        self.k1 = k1
        self.b = b
        self.doc_tokens = [tokenize(document) for document in documents]
        self.doc_len = [len(tokens) for tokens in self.doc_tokens]
        self.n_docs = len(self.doc_tokens)
        self.avg_len = sum(self.doc_len) / self.n_docs if self.n_docs else 0.0
        self.inverted: dict[str, list[tuple[int, int]]] = defaultdict(list)
        for index, tokens in enumerate(self.doc_tokens):
            for term, count in Counter(tokens).items():
                self.inverted[term].append((index, count))
        self.idf = {
            term: math.log((self.n_docs - len(postings) + 0.5) / (len(postings) + 0.5) + 1)
            for term, postings in self.inverted.items()
        }

    def top_k(self, query: str, k: int) -> list[tuple[int, float]]:
        scores: dict[int, float] = defaultdict(float)
        for term in tokenize(query):
            postings = self.inverted.get(term)
            if not postings:
                continue
            idf = self.idf[term]
            for index, tf in postings:
                length = self.doc_len[index]
                denominator = tf + self.k1 * (
                    1 - self.b + self.b * length / self.avg_len if self.avg_len else 1
                )
                scores[index] += idf * tf * (self.k1 + 1) / denominator
        return sorted(scores.items(), key=lambda item: item[1], reverse=True)[:k]


def build_prompt(record: dict, docs: list[dict], max_chars: int) -> str:
    context_parts = []
    used = 0
    for index, doc in enumerate(docs, start=1):
        text = f"[{index}] {doc['text']}"
        if used + len(text) > max_chars:
            break
        context_parts.append(text)
        used += len(text)
    context = "\n".join(context_parts) if context_parts else "（无）"
    return (
        f"以下是中国关于{record['subject_cn']}考试的单项选择题。\n"
        "请先阅读参考资料，再作答；只输出一个选项字母（A、B、C 或 D），不要输出解释。\n\n"
        f"参考资料：\n{context}\n\n"
        f"{record['question']}\n"
        f"{format_options(record['options'])}\n\n"
        "答案："
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="RAG evaluation for C-Eval subset using synthetic knowledge base.")
    parser.add_argument("--subset", default="data/subset.jsonl")
    parser.add_argument("--kb-dir", default="data/rag")
    parser.add_argument("--model-path", default="models/Qwen2.5-0.5B-Instruct")
    parser.add_argument("--adapter-path", default=None)
    parser.add_argument("--subjects", default=None, help="comma separated subjects")
    parser.add_argument("--top-k", type=int, default=3)
    parser.add_argument("--max-context-chars", type=int, default=900)
    parser.add_argument("--max-new-tokens", type=int, default=8)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--system", default="你是一个严谨的中文考试答题助手。")
    parser.add_argument("--output-dir", default="outputs/rag_eval")
    args = parser.parse_args()

    subset = read_jsonl(args.subset)
    if args.subjects:
        wanted = {item.strip() for item in args.subjects.split(",")}
        subset = [record for record in subset if record["subject"] in wanted]

    by_subject: dict[str, list[dict]] = defaultdict(list)
    for record in subset:
        by_subject[record["subject"]].append(record)

    cfg = {
        "model": {
            "name_or_path": args.model_path,
            "local_path": args.model_path,
            "local_files_only": True,
            "device": "auto",
            "torch_dtype": "auto",
        },
        "generation": {"max_new_tokens": args.max_new_tokens, "do_sample": False},
        "runtime": {"mock": False},
    }
    if args.adapter_path:
        cfg["model"]["adapter_path"] = args.adapter_path
    runner = build_runner(cfg)

    kb_dir = resolve_path(args.kb_dir)
    results = []
    per_subject = {}
    for subject, records in sorted(by_subject.items()):
        kb_path = kb_dir / f"{subject}.jsonl"
        if not kb_path.exists():
            print(f"[{subject}] no KB, skip")
            continue
        docs = read_jsonl(kb_path)
        bm25 = BM25([doc["text"] for doc in docs])
        prompts = []
        retrieved = []
        for record in records:
            query = record["question"] + " " + " ".join(record["options"].values())
            hits = bm25.top_k(query, args.top_k)
            hit_docs = [docs[index] for index, _ in hits]
            retrieved.append([{"doc_id": doc["doc_id"], "score": score} for (index, score), doc in zip(hits, hit_docs)])
            prompts.append(build_prompt(record, hit_docs, args.max_context_chars))
        outputs = []
        for start in range(0, len(prompts), args.batch_size):
            batch = prompts[start : start + args.batch_size]
            outputs.extend(runner.generate(batch, args.system, cfg["generation"], 1))
        correct = 0
        for record, prompt, hits, sample in zip(records, prompts, retrieved, outputs):
            text = sample[0]["text"]
            extracted = parse_answer(text)
            is_correct = extracted == record["answer"]
            correct += int(is_correct)
            results.append(
                {
                    "sample_id": record["sample_id"],
                    "subject": subject,
                    "question": record["question"],
                    "reference": record["answer"],
                    "extracted": extracted,
                    "correct": is_correct,
                    "raw_output": text,
                    "prompt": prompt,
                    "retrieved": hits,
                }
            )
        per_subject[subject] = {
            "n": len(records),
            "correct": correct,
            "accuracy": correct / len(records),
        }
        print(f"[{subject}] {correct}/{len(records)} = {correct / len(records):.1%}", flush=True)

    total = len(results)
    total_correct = sum(1 for row in results if row["correct"])
    summary = {
        "model": args.model_path,
        "adapter": args.adapter_path,
        "top_k": args.top_k,
        "n": total,
        "correct": total_correct,
        "accuracy": total_correct / total if total else 0.0,
        "per_subject": per_subject,
    }
    output_dir = resolve_path(args.output_dir)
    write_jsonl(output_dir / "per_question.jsonl", results)
    (output_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"Wrote {output_dir / 'per_question.jsonl'}")


if __name__ == "__main__":
    main()
