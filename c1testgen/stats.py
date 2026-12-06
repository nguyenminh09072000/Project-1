"""Thống kê dùng chung: khoảng tin cậy Wilson, bootstrap, hiệu chỉnh Rogan-Gladen."""
from __future__ import annotations

import math
import random


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float, float]:
    if n == 0:
        return (float("nan"),) * 3
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, max(0.0, c - h), min(1.0, c + h)


def bootstrap_mean(xs: list[float], iters: int = 10000, seed: int = 1) -> tuple[float, float, float]:
    xs = [x for x in xs if x == x]
    if not xs:
        return (float("nan"),) * 3
    rng = random.Random(seed)
    means = sorted(sum(rng.choices(xs, k=len(xs))) / len(xs) for _ in range(iters))
    return sum(xs) / len(xs), means[int(0.025 * iters)], means[int(0.975 * iters) - 1]


def rogan_gladen(observed_rate: float, tpr: float, fpr: float) -> float:
    """Ước lượng tỉ lệ thật từ tỉ lệ quan sát của bộ phân loại có độ nhạy tpr và tỉ lệ dương giả fpr."""
    if tpr - fpr <= 0:
        return float("nan")
    return min(1.0, max(0.0, (observed_rate - fpr) / (tpr - fpr)))
