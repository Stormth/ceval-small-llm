"""更宽松的答案抽取（实验版，不接入主流程）。

与 parsing.py 的区别：
- 不只看最后一行，全文扫描；
- 规则更多，能识别“选项 D 正确”“C. 选项内容”等；
- 按优先级选答案，同级取最后一次出现；
- 增加选项文本兜底（需要传入 options）。

注意：这会改变评测口径，结果不能和冻结口径直接混用。
"""

from __future__ import annotations

import re

LETTERS = "ABCD"

_FULLWIDTH = str.maketrans(
    {
        "Ａ": "A",
        "Ｂ": "B",
        "Ｃ": "C",
        "Ｄ": "D",
        "ａ": "a",
        "ｂ": "b",
        "ｃ": "c",
        "ｄ": "d",
        "：": ":",
        "（": "(",
        "）": ")",
    }
)

# 1. 明确答案：答案：D / 答案是D / 答案选D / 最终答案为D / 正确答案是选项D
_EXPLICIT = re.compile(
    r"(?:最终答案|正确答案|答案)\s*(?:应该是|应是|是|为|选|选择)?\s*[:：]?\s*"
    r"[\(（\[【]?\s*(?:选项\s*)?([ABCD])(?![A-Za-z])",
    re.I,
)

# 2. 选择动作：故选D / 应选D / 选择：D / 选D
_SELECT = re.compile(
    r"(?:故选|应选|选择|选)\s*[:：]?\s*[\(（\[【]?\s*([ABCD])(?![A-Za-z])",
    re.I,
)

# 3. 肯定某个选项：选项D正确 / 选项 B（…）是对的 / C选项最合适
_POS_OPTION_A = re.compile(
    r"选项\s*([ABCD])\s*(?:[（(][^）)\n]{0,24}[）)])?\s*(?:是|为)?\s*"
    r"(?:正确|对的|符合题意|成立|最合适|最符合|最佳)",
    re.I,
)
_POS_OPTION_B = re.compile(
    r"([ABCD])\s*选项\s*(?:[（(][^）)\n]{0,24}[）)])?\s*(?:是|为)?\s*"
    r"(?:正确|对的|符合题意|成立|最合适|最符合|最佳)",
    re.I,
)

# 4. 单独一行只有字母：B / B. / (B)
_BARE_LINE = re.compile(
    r"^[ \t]*[\(（\[【]?[ \t]*([ABCD])[ \t]*[\)）\]】]?[ \t]*[。.]?[ \t]*$",
    re.M,
)

# 5. 行首是“B. 内容”或“B) 内容”
_PREFIX_LINE = re.compile(
    r"^[ \t]*[\(（\[【]?[ \t]*([ABCD])[ \t]*[\)）\]】]?[ \t]*[.)）.、:：][ \t]*(.+)$",
    re.M,
)


def _normalize(text: str) -> str:
    text = text.translate(_FULLWIDTH)
    for mark in ("**", "__", "`"):
        text = text.replace(mark, "")
    return text


def _option_text_fallback(text: str, options: dict[str, str] | None) -> str | None:
    if not options:
        return None
    hits = []
    for letter in LETTERS:
        value = str(options.get(letter, "")).strip()
        if len(value) >= 6 and value in text:
            hits.append(letter)
    return hits[0] if len(hits) == 1 else None


def parse_answer_v2(text: str, options: dict[str, str] | None = None) -> str | None:
    """全文扫描，按优先级抽一个 A/B/C/D；抽不到返回 None。"""
    if not text:
        return None
    text = _normalize(text)

    # 1. 明确的“答案”表述：取最后一次
    explicit = [m.group(1).upper() for m in _EXPLICIT.finditer(text)]
    if explicit:
        return explicit[-1]

    # 2. “故选/应选/选择”：取最后一次
    selected = [m.group(1).upper() for m in _SELECT.finditer(text)]
    if selected:
        return selected[-1]

    # 3. “选项X正确 / X选项正确”：取最后一次
    positive = [(m.start(), m.group(1).upper()) for m in _POS_OPTION_A.finditer(text)]
    positive += [(m.start(), m.group(1).upper()) for m in _POS_OPTION_B.finditer(text)]
    if positive:
        positive.sort(key=lambda item: item[0])
        return positive[-1][1]

    # 4. 单独一行字母：取最后一次
    bare = [m.group(1).upper() for m in _BARE_LINE.finditer(text)]
    if bare:
        return bare[-1]

    # 5. 全文只有一条“X. 内容”：认为这是模型给出的选项
    prefixes = [m.group(1).upper() for m in _PREFIX_LINE.finditer(text)]
    if len(prefixes) == 1:
        return prefixes[0]

    # 6. 选项文本兜底：只有唯一一个选项文本完整出现时才采用
    return _option_text_fallback(text, options)
