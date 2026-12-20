#!/usr/bin/env python3
"""Mechanical diagnostics for Chinese short-video script recreation.

The metrics are editorial hints only. They are not an originality certificate,
copyright analysis, or prediction of a platform's moderation outcome.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Iterable


SENTENCE_SPLIT_RE = re.compile(r"(?<=[。！？!?；;])\s*|\n+")
CLAUSE_SPLIT_RE = re.compile(r"[，,。！？!?；;：:\n]+")
AI_CLICHE_PATTERNS = (
    r"值得一提的是",
    r"不仅如此",
    r"总而言之",
    r"综上所述",
    r"归根结底",
    r"让我们一起",
    r"在[^，。！？\n]{1,12}的世界里",
    r"内在消耗",
    r"情感内耗",
    r"情绪价值",
    r"认知重塑",
    r"底层逻辑",
    r"深度赋能",
    r"人际边界",
    r"开启[^，。！？\n]{1,10}之旅",
)
ARABIC_NUMBER = r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?"
CHINESE_NUMBER = r"[一二三四五六七八九十百千万亿两〇零]+"
NUMBER_UNIT = (
    r"(?:年|月|日|天|小时|分钟|秒|岁|个|位|条|本|册|套|次|元|块|%|％|"
    r"颗|人|层|首|集|页|章|节|段|斤|公斤|克|毫升|米|厘米|公里|万|亿)"
)
NUMBER_RE = re.compile(
    rf"(?<![A-Za-z0-9])(?:{ARABIC_NUMBER}{NUMBER_UNIT}?|{CHINESE_NUMBER}{NUMBER_UNIT})"
)


def normalize(text: str) -> str:
    """Normalize Unicode and common whitespace without changing wording."""
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[\t\u00A0\u3000]+", " ", text)
    text = re.sub(r" +", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def effective_text(text: str) -> str:
    """Keep Han characters, letters, and digits for literal comparisons."""
    return "".join(ch.lower() for ch in normalize(text) if ch.isalnum())


def remove_approved(text: str, approved: Iterable[str]) -> str:
    result = normalize(text)
    for span in approved:
        span = normalize(span)
        if span:
            result = result.replace(span, "")
    return result


def split_sentences(text: str) -> list[str]:
    return [s.strip() for s in SENTENCE_SPLIT_RE.split(normalize(text)) if s.strip()]


def repeated_sentences(source: str, draft: str, min_chars: int = 8) -> list[str]:
    source_set = {
        effective_text(sentence)
        for sentence in split_sentences(source)
        if len(effective_text(sentence)) >= min_chars
    }
    matches: list[str] = []
    for sentence in split_sentences(draft):
        eff = effective_text(sentence)
        if len(eff) >= min_chars and eff in source_set:
            matches.append(sentence)
    return matches


def ngrams(text: str, n: int = 4) -> set[str]:
    eff = effective_text(text)
    if len(eff) < n:
        return {eff} if eff else set()
    return {eff[i : i + n] for i in range(len(eff) - n + 1)}


def jaccard_ngrams(source: str, draft: str, n: int = 4) -> float:
    a, b = ngrams(source, n), ngrams(draft, n)
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def longest_common_substring(source: str, draft: str) -> tuple[int, str]:
    """Return longest literal common substring on effective text."""
    a, b = effective_text(source), effective_text(draft)
    if not a or not b:
        return 0, ""
    if len(a) > len(b):
        a, b = b, a

    previous = [0] * (len(a) + 1)
    best_len = 0
    best_end = 0
    for j, char_b in enumerate(b, start=1):
        current = [0] * (len(a) + 1)
        for i, char_a in enumerate(a, start=1):
            if char_a == char_b:
                current[i] = previous[i - 1] + 1
                if current[i] > best_len:
                    best_len = current[i]
                    best_end = j
        previous = current
    return best_len, b[best_end - best_len : best_end]


def number_tokens(text: str) -> list[str]:
    return NUMBER_RE.findall(normalize(text))


def multiset_difference(left: list[str], right: list[str]) -> list[str]:
    remaining = list(right)
    diff: list[str] = []
    for token in left:
        try:
            remaining.remove(token)
        except ValueError:
            diff.append(token)
    return diff


def estimate_minutes(char_count: int, chars_per_minute: int) -> float:
    if chars_per_minute <= 0:
        raise ValueError("chars_per_minute must be positive")
    return char_count / chars_per_minute


def detect_ai_cliches(text: str) -> list[str]:
    normalized = normalize(text)
    hits: list[str] = []
    for pattern in AI_CLICHE_PATTERNS:
        for match in re.finditer(pattern, normalized):
            phrase = match.group(0)
            if phrase not in hits:
                hits.append(phrase)
    return hits


def detect_long_breath_clauses(text: str, max_chars: int = 25) -> list[str]:
    clauses: list[str] = []
    for raw in CLAUSE_SPLIT_RE.split(normalize(text)):
        piece = raw.strip()
        if len(effective_text(piece)) > max_chars:
            clauses.append(piece)
    return clauses


def detect_long_paragraphs(text: str, max_chars: int = 100) -> list[dict[str, object]]:
    paragraphs = [p.strip() for p in re.split(r"\n+", normalize(text)) if p.strip()]
    long_items: list[dict[str, object]] = []
    for idx, para in enumerate(paragraphs, start=1):
        eff_len = len(effective_text(para))
        if eff_len > max_chars:
            long_items.append(
                {
                    "paragraph_index": idx,
                    "effective_chars": eff_len,
                    "preview": para[:28] + ("…" if len(para) > 28 else ""),
                }
            )
    return long_items


def analyze(
    source: str,
    draft: str,
    approved: Iterable[str] = (),
    chars_per_minute: int = 280,
) -> dict[str, object]:
    source_normalized = normalize(source)
    draft_normalized = normalize(draft)
    source_for_overlap = remove_approved(source_normalized, approved)
    draft_for_overlap = remove_approved(draft_normalized, approved)
    source_count = len(effective_text(source_normalized))
    draft_count = len(effective_text(draft_normalized))
    longest_len, longest_text = longest_common_substring(
        source_for_overlap, draft_for_overlap
    )
    source_numbers = number_tokens(source_normalized)
    draft_numbers = number_tokens(draft_normalized)

    return {
        "notice": "Diagnostics only; not an originality or platform-safety score.",
        "effective_characters": {
            "source": source_count,
            "draft": draft_count,
            "draft_change_ratio": (
                round((draft_count - source_count) / source_count, 4)
                if source_count
                else None
            ),
        },
        "estimated_ai_voice_minutes": round(
            estimate_minutes(draft_count, chars_per_minute), 2
        ),
        "literal_overlap": {
            "character_4gram_jaccard_hint": round(
                jaccard_ngrams(source_for_overlap, draft_for_overlap, 4), 4
            ),
            "longest_common_effective_span_length": longest_len,
            "longest_common_effective_span": longest_text,
            "repeated_full_sentences": repeated_sentences(
                source_for_overlap, draft_for_overlap
            ),
        },
        "number_tokens": {
            "source": source_numbers,
            "draft": draft_numbers,
            "missing_from_draft": multiset_difference(source_numbers, draft_numbers),
            "new_in_draft": multiset_difference(draft_numbers, source_numbers),
        },
        "voice_and_rhythm_hints": {
            "ai_cliche_hits": detect_ai_cliches(draft_normalized),
            "long_breath_clauses": detect_long_breath_clauses(draft_normalized),
            "long_paragraphs": detect_long_paragraphs(draft_normalized),
        },
        "approved_verbatim_spans": list(approved),
        "chars_per_minute": chars_per_minute,
    }


def resolve_authorized_path(raw_path: str, allowed_root: Path) -> Path:
    """Resolve a file path and ensure it stays inside the authorized directory."""
    root = allowed_root.resolve()
    candidate = Path(raw_path)
    if not candidate.is_absolute():
        candidate = root / candidate
    resolved = candidate.resolve()
    if not resolved.is_relative_to(root):
        raise ValueError(
            f"Refused to read path outside authorized directory ({root}): {raw_path}"
        )
    if not resolved.is_file():
        raise FileNotFoundError(f"Input file not found inside authorized directory: {resolved}")
    return resolved


def read_text(path: str, allowed_root: Path | None = None) -> str:
    if path == "-":
        return sys.stdin.read()
    root = allowed_root if allowed_root is not None else Path.cwd()
    safe_path = resolve_authorized_path(path, root)
    return safe_path.read_text(encoding="utf-8-sig")


def human_summary(result: dict[str, object]) -> str:
    counts = result["effective_characters"]
    overlap = result["literal_overlap"]
    numbers = result["number_tokens"]
    rhythm = result["voice_and_rhythm_hints"]
    lines = [
        str(result["notice"]),
        f"有效字符：原稿 {counts['source']} / 成稿 {counts['draft']}",
        f"长度变化：{counts['draft_change_ratio']}",
        f"预计AI配音：{result['estimated_ai_voice_minutes']} 分钟 "
        f"（按 {result['chars_per_minute']} 字符/分钟）",
        f"字符4-gram字面重合启发值：{overlap['character_4gram_jaccard_hint']}",
        f"最长连续复用：{overlap['longest_common_effective_span_length']} 字符 "
        f"[{overlap['longest_common_effective_span']}]",
        f"完整重复句：{len(overlap['repeated_full_sentences'])} 条",
        f"成稿遗漏数字：{numbers['missing_from_draft']}",
        f"成稿新增数字：{numbers['new_in_draft']}",
        f"AI书面腔命中：{rhythm['ai_cliche_hits']}",
        f"超长无停顿气口句（>25字）：{len(rhythm['long_breath_clauses'])} 句",
        f"超长段落（>100字，建议拆段适配分镜）：{len(rhythm['long_paragraphs'])} 段",
    ]
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, help="Reference script file")
    parser.add_argument("--draft", required=True, help="Recreated script file")
    parser.add_argument(
        "--approved",
        action="append",
        default=[],
        help="Approved verbatim span; repeat for multiple spans",
    )
    parser.add_argument(
        "--chars-per-minute",
        type=int,
        default=280,
        help="AI voice speed used for duration estimate (default: 280)",
    )
    parser.add_argument(
        "--allowed-dir",
        default=".",
        help="Authorized base directory for --source and --draft (default: current working directory)",
    )
    parser.add_argument("--json", action="store_true", help="Output JSON")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.chars_per_minute <= 0:
        print("--chars-per-minute must be positive", file=sys.stderr)
        return 2
    allowed_root = Path(args.allowed_dir).resolve()
    try:
        source_text = read_text(args.source, allowed_root=allowed_root)
        draft_text = read_text(args.draft, allowed_root=allowed_root)
    except (ValueError, FileNotFoundError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    result = analyze(
        source_text,
        draft_text,
        approved=args.approved,
        chars_per_minute=args.chars_per_minute,
    )
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(human_summary(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
