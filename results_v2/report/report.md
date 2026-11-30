# Kết quả thí nghiệm C1 – Sinh unit test bằng AI vs. Pynguin

Số module: 8 · số lần lặp: 3 · công cụ: pynguin, llm_zero, llm_repair, llm_cov, llm_mut

## 1. Tổng hợp (trung bình trên các module × lần lặp)

| Công cụ | Line cov. | Branch cov. | Mutation score | #test (sau làm sạch) | Tỉ lệ test pass ban đầu | Thời gian sinh (s) | Chi phí LLM (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pynguin (DynaMOSA) | 94.6% | 89.1% | 56.9% | 45.2 | 99.2% | 370 | 0.000 |
| LLM – zero-shot | 91.3% | 90.4% | 82.2% | 186.9 | 91.4% | 133 | 0.018 |
| LLM + repair | 99.7% | 98.7% | 90.3% | 216.5 | 100.0% | 150 | 0.022 |
| LLM + repair + coverage | 100.0% | 100.0% | 90.8% | 221.1 | 100.0% | 163 | 0.026 |
| LLM + repair + cov + mutation | 100.0% | 100.0% | 94.2% | 232.0 | 100.0% | 261 | 0.031 |

## Line coverage theo module

| Module | Pynguin (DynaMOSA) | LLM – zero-shot | LLM + repair | LLM + repair + coverage | LLM + repair + cov + mutation |
|---|---:|---:|---:|---:|---:|
| `boltons.mathutils` | 97.9% ±1.4% | 100.0% ±0.0% | 100.0% ±0.0% | 100.0% ±0.0% | 100.0% ±0.0% |
| `boltons.strutils` | 88.7% ±7.7% | 98.4% ±0.8% | 99.1% ±0.2% | 100.0% ±0.0% | 100.0% ±0.0% |
| `flutils.namedtupleutils` | 98.6% ±0.0% | 100.0% ±0.0% | 100.0% ±0.0% | 100.0% ±0.0% | 100.0% ±0.0% |
| `flutils.strutils` | 100.0% ±0.0% | 100.0% ±0.0% | 100.0% ±0.0% | 100.0% ±0.0% | 100.0% ±0.0% |
| `string_utils.manipulation` | 99.0% ±0.9% | 99.0% ±0.9% | 99.0% ±0.9% | 100.0% ±0.0% | 100.0% ±0.0% |
| `string_utils.validation` | 91.2% ±1.4% | 99.8% ±0.4% | 99.8% ±0.4% | 100.0% ±0.0% | 100.0% ±0.0% |
| `toolz.dicttoolz` | 97.5% ±1.5% | 100.0% ±0.0% | 100.0% ±0.0% | 100.0% ±0.0% | 100.0% ±0.0% |
| `toolz.itertoolz` | 84.1% ±1.7% | 33.2% ±57.6% | 99.5% ±0.3% | 100.0% ±0.0% | 100.0% ±0.0% |

![Line coverage](line_coverage.png)

## Branch coverage theo module

| Module | Pynguin (DynaMOSA) | LLM – zero-shot | LLM + repair | LLM + repair + coverage | LLM + repair + cov + mutation |
|---|---:|---:|---:|---:|---:|
| `boltons.mathutils` | 93.3% ±3.1% | 100.0% ±0.0% | 100.0% ±0.0% | 100.0% ±0.0% | 100.0% ±0.0% |
| `boltons.strutils` | 81.9% ±12.6% | 97.3% ±1.3% | 98.3% ±0.7% | 100.0% ±0.0% | 100.0% ±0.0% |
| `flutils.namedtupleutils` | 86.7% ±0.0% | 94.4% ±1.9% | 94.4% ±1.9% | 100.0% ±0.0% | 100.0% ±0.0% |
| `flutils.strutils` | 100.0% ±0.0% | 100.0% ±0.0% | 100.0% ±0.0% | 100.0% ±0.0% | 100.0% ±0.0% |
| `string_utils.manipulation` | 100.0% ±0.0% | 100.0% ±0.0% | 100.0% ±0.0% | 100.0% ±0.0% | 100.0% ±0.0% |
| `string_utils.validation` | 82.3% ±0.9% | 99.5% ±0.9% | 99.5% ±0.9% | 100.0% ±0.0% | 100.0% ±0.0% |
| `toolz.dicttoolz` | 91.3% ±6.0% | 99.2% ±1.4% | 99.2% ±1.4% | 100.0% ±0.0% | 100.0% ±0.0% |
| `toolz.itertoolz` | 77.0% ±2.2% | 32.8% ±56.8% | 98.3% ±0.6% | 100.0% ±0.0% | 100.0% ±0.0% |

![Branch coverage](branch_coverage.png)

## Mutation score theo module

| Module | Pynguin (DynaMOSA) | LLM – zero-shot | LLM + repair | LLM + repair + coverage | LLM + repair + cov + mutation |
|---|---:|---:|---:|---:|---:|
| `boltons.mathutils` | 67.8% ±10.5% | 96.5% ±3.1% | 96.5% ±3.1% | 96.5% ±3.1% | 100.0% ±0.0% |
| `boltons.strutils` | 38.6% ±8.2% | 58.6% ±1.4% | 60.0% ±0.7% | 60.5% ±0.7% | 63.0% ±0.6% |
| `flutils.namedtupleutils` | 53.7% ±0.0% | 92.0% ±4.3% | 92.0% ±4.3% | 92.0% ±4.3% | 98.2% ±1.9% |
| `flutils.strutils` | 72.1% ±30.3% | 100.0% ±0.0% | 100.0% ±0.0% | 100.0% ±0.0% | 100.0% ±0.0% |
| `string_utils.manipulation` | 80.8% ±3.3% | 89.1% ±2.1% | 89.1% ±2.1% | 92.6% ±0.2% | 98.9% ±0.5% |
| `string_utils.validation` | 45.1% ±1.5% | 89.4% ±0.9% | 89.4% ±0.9% | 89.4% ±0.9% | 94.6% ±0.7% |
| `toolz.dicttoolz` | 46.1% ±2.5% | 100.0% ±0.0% | 100.0% ±0.0% | 100.0% ±0.0% | 100.0% ±0.0% |
| `toolz.itertoolz` | 51.3% ±2.0% | 31.7% ±54.9% | 95.1% ±0.0% | 95.6% ±0.0% | 99.3% ±0.3% |

![Mutation score](mutation_score.png)

## So sánh thống kê với Pynguin

Ghép cặp theo (module, lần lặp). Wilcoxon signed-rank (hai phía) và hiệu ứng Vargha–Delaney Â12 (> 0.5 nghĩa là biến thể LLM tốt hơn).

| Biến thể | Chỉ số | Δ trung bình | p (Wilcoxon) | Â12 | Độ lớn |
|---|---|---:|---:|---:|---|
| LLM – zero-shot | Line coverage | -3.3% | 0.0129 | 0.77 | large |
| LLM – zero-shot | Branch coverage | +1.3% | 0.0278 | 0.74 | large |
| LLM – zero-shot | Mutation score | +25.2% | 0.0017 | 0.86 | large |
| LLM + repair | Line coverage | +5.1% | 0.0001 | 0.86 | large |
| LLM + repair | Branch coverage | +9.7% | 0.0002 | 0.80 | large |
| LLM + repair | Mutation score | +33.3% | 0.0000 | 0.94 | large |
| LLM + repair + coverage | Line coverage | +5.4% | 0.0001 | 0.92 | large |
| LLM + repair + coverage | Branch coverage | +10.9% | 0.0002 | 0.88 | large |
| LLM + repair + coverage | Mutation score | +33.9% | 0.0000 | 0.94 | large |
| LLM + repair + cov + mutation | Line coverage | +5.4% | 0.0001 | 0.92 | large |
| LLM + repair + cov + mutation | Branch coverage | +10.9% | 0.0002 | 0.88 | large |
| LLM + repair + cov + mutation | Mutation score | +37.3% | 0.0000 | 0.96 | large |

## Ghi chú phương pháp

- Mọi bộ test (của mọi công cụ) đi qua cùng một bước làm sạch: loại file không import được, loại test fail hoặc flaky (chạy lại 2 lần). Coverage và mutation score được đo trên bộ test đã làm sạch.
- Coverage: coverage.py (`--branch`), chỉ tính file module đang kiểm thử.
- Mutation score = killed / (killed + survived) theo mutmut; mutant timeout được tính là killed.
- Các biến thể `llm_*` là các ảnh chụp liên tiếp của cùng một lần chạy LLM (nghiên cứu loại bỏ – ablation): chi phí/thời gian là luỹ kế đến giai đoạn đó.
