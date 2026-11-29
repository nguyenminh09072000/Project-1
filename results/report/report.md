# Kết quả thí nghiệm C1 – Sinh unit test bằng AI vs. Pynguin

Số module: 8 · số lần lặp: 1 · công cụ: pynguin

## 1. Tổng hợp (trung bình trên các module × lần lặp)

| Công cụ | Line cov. | Branch cov. | Mutation score | #test (sau làm sạch) | Tỉ lệ test pass ban đầu | Thời gian sinh (s) | Chi phí LLM (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pynguin (DynaMOSA) | 94.0% | 87.9% | 57.8% | 46.8 | 99.9% | 560 | 0.000 |

## Line coverage theo module

| Module | Pynguin (DynaMOSA) |
|---|---:|
| `boltons.mathutils` | 99.1% |
| `boltons.strutils` | 91.4% |
| `flutils.namedtupleutils` | 98.6% |
| `flutils.strutils` | 100.0% |
| `string_utils.manipulation` | 98.5% |
| `string_utils.validation` | 90.1% |
| `toolz.dicttoolz` | 96.2% |
| `toolz.itertoolz` | 78.2% |

![Line coverage](line_coverage.png)

## Branch coverage theo module

| Module | Pynguin (DynaMOSA) |
|---|---:|
| `boltons.mathutils` | 96.0% |
| `boltons.strutils` | 86.9% |
| `flutils.namedtupleutils` | 86.7% |
| `flutils.strutils` | 100.0% |
| `string_utils.manipulation` | 100.0% |
| `string_utils.validation` | 81.2% |
| `toolz.dicttoolz` | 85.7% |
| `toolz.itertoolz` | 66.7% |

![Branch coverage](branch_coverage.png)

## Mutation score theo module

| Module | Pynguin (DynaMOSA) |
|---|---:|
| `boltons.mathutils` | 66.4% |
| `boltons.strutils` | 36.4% |
| `flutils.namedtupleutils` | 53.7% |
| `flutils.strutils` | 95.9% |
| `string_utils.manipulation` | 80.3% |
| `string_utils.validation` | 45.7% |
| `toolz.dicttoolz` | 45.0% |
| `toolz.itertoolz` | 39.1% |

![Mutation score](mutation_score.png)

## So sánh thống kê với Pynguin

Ghép cặp theo (module, lần lặp). Wilcoxon signed-rank (hai phía) và hiệu ứng Vargha–Delaney Â12 (> 0.5 nghĩa là biến thể LLM tốt hơn).

| Biến thể | Chỉ số | Δ trung bình | p (Wilcoxon) | Â12 | Độ lớn |
|---|---|---:|---:|---:|---|

## Ghi chú phương pháp

- Mọi bộ test (của mọi công cụ) đi qua cùng một bước làm sạch: loại file không import được, loại test fail hoặc flaky (chạy lại 2 lần). Coverage và mutation score được đo trên bộ test đã làm sạch.
- Coverage: coverage.py (`--branch`), chỉ tính file module đang kiểm thử.
- Mutation score = killed / (killed + survived) theo mutmut; mutant timeout được tính là killed.
- Các biến thể `llm_*` là các ảnh chụp liên tiếp của cùng một lần chạy LLM (nghiên cứu loại bỏ – ablation): chi phí/thời gian là luỹ kế đến giai đoạn đó.
