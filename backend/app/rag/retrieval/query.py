"""Query understanding and rewrite."""

from __future__ import annotations

import re


def normalize_query(query: str) -> str:
    """规范化查询."""

    return re.sub(r"\s+", " ", query).strip()


def rewrite_query(query: str) -> list[str]:
    """生成检索改写."""

    normalized = normalize_query(query)
    rewrites = [normalized]

    if "经营" in normalized and "情况" in normalized:
        rewrites.append(normalized.replace("经营情况", "经营表现"))
    if "增长原因" in normalized:
        rewrites.append(normalized.replace("增长原因", "业绩增长驱动因素"))
    if "新能源车" in normalized:
        rewrites.append(normalized.replace("新能源车", "新能源汽车"))

    return list(dict.fromkeys(rewrites))


def tokenize(text: str) -> list[str]:
    """简单中文切词."""

    try:
        import jieba

        tokens = [token.strip() for token in jieba.cut(text) if token.strip()]
        if tokens:
            return tokens
    except ImportError:
        pass

    return [char for char in text if char.strip()]
