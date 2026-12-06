# C1 – Sinh unit test tự động bằng AI

So sánh bộ sinh unit test dựa trên LLM (Claude) với công cụ sinh test truyền thống
dựa trên tìm kiếm (**Pynguin**, thuật toán DynaMOSA) trên các dự án Python mã nguồn mở;
đo **line/branch coverage** (coverage.py) và **mutation score** (mutmut).

## 1. Câu hỏi nghiên cứu

| RQ | Câu hỏi | Chỉ số |
|---|---|---|
| RQ1 | Test do LLM sinh có độ phủ cao hơn Pynguin không? | line coverage, branch coverage |
| RQ2 | Test do LLM sinh có khả năng phát hiện lỗi (mutant) tốt hơn không? | mutation score |
| RQ3 | Mỗi vòng phản hồi (sửa lỗi, coverage, mutation) đóng góp bao nhiêu? | so sánh 4 biến thể `llm_*` |
| RQ4 | Chi phí: tỉ lệ test chạy được ngay, thời gian, tiền API? | pass rate ban đầu, giây, USD |

## 2. Công cụ đề xuất (LLM) – pipeline

```
 mã nguồn module ──► [1] sinh ban đầu ──► llm_zero
                        │
                        ▼
                     [2] chạy pytest → gửi traceback cho LLM sửa (≤ N vòng)
                         → xoá test vẫn fail                           ──► llm_repair
                        │
                        ▼
                     [3] đo coverage → gửi dòng/nhánh chưa phủ (đánh dấu >>)
                         → LLM viết thêm test → sửa lỗi                ──► llm_cov
                        │
                        ▼
                     [4] chạy mutmut → gửi diff các mutant sống sót
                         → LLM viết test giết mutant → sửa lỗi         ──► llm_mut
```

Mỗi giai đoạn lưu một "ảnh chụp" bộ test, nên một lần chạy cho ra 4 biến thể để
làm nghiên cứu loại bỏ (ablation). Toàn bộ là một hội thoại append-only với Claude
(`claude-opus-5-5`, adaptive thinking, prompt caching).

## 3. Cấu trúc thư mục

```
config.yaml              cấu hình: dự án, module, mô hình, ngân sách Pynguin, ...
c1testgen/
  benchmarks.py          tải dự án mã nguồn mở (phiên bản cố định) từ PyPI
  llm.py, prompts.py     gọi Claude + mẫu prompt
  llm_generator.py       pipeline sinh test bằng LLM (4 giai đoạn)
  pynguin_runner.py      baseline Pynguin
  execution.py           chạy pytest, phân tích JUnit XML, xoá test fail/flaky
  coverage_eval.py       đo line/branch coverage, chú thích dòng chưa phủ
  mutation.py            mutation testing (engine fast / mutmut), diff các mutant sống sót
  mutworker.py           worker thường trực của engine fast
  evaluate.py            đánh giá đồng nhất mọi bộ test → results/metrics.csv
  report.py              bảng + biểu đồ + kiểm định Wilcoxon / Vargha–Delaney Â12
benchmarks/src/          mã nguồn các dự án (sinh bởi lệnh setup)
results/
  tests/rep<k>/<tool>/<module>/   test sinh ra (+ meta.json, _cleaned/)
  metrics.csv                     một dòng / (lần lặp, công cụ, module)
  report/report.md + *.png        báo cáo
```

## 4. Cài đặt

Yêu cầu: Python 3.10–3.11 (Pynguin 0.48), Windows/Linux/macOS.

```bash
python -m venv .venv
.venv\Scripts\activate            # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

Khoá API Claude: đặt biến môi trường `ANTHROPIC_API_KEY` (hoặc đăng nhập bằng `ant auth login`).

> ⚠️ Pynguin và các test sinh ra **thực thi mã của dự án được kiểm thử**. Chỉ chạy
> trên mã bạn tin cậy. Biến `PYNGUIN_DANGER_AWARE` được đặt tự động.

## 5. Chạy thí nghiệm

```bash
python -m c1testgen setup                          # tải 4 dự án / 8 module
python -m c1testgen generate --tool pynguin        # ~5 phút/module (max_search_time)
python -m c1testgen generate --tool llm            # cần ANTHROPIC_API_KEY
python -m c1testgen evaluate --jobs 2              # coverage + mutation (lâu nhất)
python -m c1testgen report                         # results/report/report.md
```

Chạy thử nhanh trên 1 module:

```bash
python -m c1testgen generate --tool pynguin llm --module string_utils.validation
python -m c1testgen evaluate --module string_utils.validation
python -m c1testgen report
```

Lặp nhiều lần (để có kiểm định thống kê): đặt `evaluation.repetitions: 3` (hoặc `--reps 3`).

## 6. Phương pháp đánh giá (đảm bảo công bằng)

- **Cùng một quy trình làm sạch cho mọi công cụ**: loại file không import được; chạy
  pytest, xoá test fail; chạy lại lần 2 để loại test flaky. Coverage và mutation score
  đo trên bộ test đã làm sạch (test hồi quy phải pass trên mã gốc).
- **Coverage**: `coverage run --branch`, chỉ tính file của module đang kiểm thử.
- **Mutation score** = killed / (killed + survived); mutant gây treo (timeout) tính là
  killed. Tập mutant chỉ phụ thuộc module → so sánh được giữa các công cụ.
  - Toán tử đột biến: của **mutmut 2.x** (mutmut 3 không chạy trên Windows).
  - Engine `fast` (mặc định, `evaluation.mutation_engine`): sinh *đúng* tập mutant của mutmut
    qua API `mutmut.list_mutations/mutate`, nhưng chạy pytest trong một worker thường trực
    và nạp lại module cho mỗi mutant (cách mutmut dùng cho runner in-process). Lý do: trên
    máy Windows này mỗi lần khởi động pytest mất 4–7 s, nên `mutmut run` (1 tiến trình /
    mutant) mất hàng chục giờ cho cả thí nghiệm.
  - Kiểm chứng: trên `flutils.strutils` + bộ test Pynguin, `mutmut run` và engine `fast`
    cho kết quả giống hệt (49 mutant, 47 killed, cùng 2 mutant sống sót ở dòng 40 và 233),
    thời gian 45 s so với khoảng 4 phút. Có thể đối chiếu lại bằng `mutation_engine: mutmut`.
- **Ngân sách**: Pynguin `max_search_time` (mặc định 300 s/module) + tối đa
  `max_mutation_time` (600 s) cho bước sinh assertion bằng phân tích đột biến; không có
  giới hạn này, `boltons.strutils` (1564 mutant × ~6,5 s) mất ~2,8 giờ. Với 7 module còn lại
  bước này luôn kết thúc dưới 600 s nên giới hạn không ảnh hưởng.
  `subprocess_if_recommended: false`: Pynguin tự chạy mỗi test trong tiến trình riêng khi
  cho rằng module dùng C extension; trên Windows điều này khiến tìm kiếm trên
  `boltons.strutils` chỉ được 4 vòng lặp / 300 s (coverage 3%). Đã kiểm tra: 7 module còn lại
  không kích hoạt chế độ này nên tuỳ chọn không thay đổi kết quả của chúng. LLM: số vòng phản
  hồi cố định (`max_repair_iters`, `coverage_rounds`, `mutation_rounds`). Báo cáo cả
  thời gian thực và chi phí API.
- **Không rò rỉ test của developer**: chỉ lấy thư mục package từ PyPI, không có thư mục
  test của dự án.
- **Thống kê**: Wilcoxon signed-rank ghép cặp theo (module, lần lặp) và Â12.

## 7. Hạn chế / mối đe doạ tính hợp lệ

- LLM có thể đã "thấy" mã nguồn các thư viện phổ biến khi huấn luyện (data contamination).
- Test oracle là hồi quy: test chỉ khẳng định hành vi hiện tại, không phát hiện lỗi đã có sẵn.
- Mutation score phụ thuộc toán tử của mutmut; mutant tương đương không được loại bỏ.
- Bài so sánh với EvoSuite (Java) chưa được thực hiện; có thể mở rộng với PIT làm
  công cụ mutation (môi trường hiện có JDK 21, trong khi EvoSuite cần JDK 8/9–11).

## 8. Kiểm tra nhanh không tốn phí

`python scripts/offline_smoke_test.py` thay Claude bằng một client giả lập (trả về test có
kỳ vọng sai cố ý) để kiểm tra toàn bộ pipeline: sửa lỗi, làm sạch, vòng coverage, vòng
mutation. Kết quả ghi vào `<work_dir>/smoke_results`, không đụng tới `results/`.

## 9. Báo cáo môn học

Xem [docs/bao_cao.md](docs/bao_cao.md) (bản Word: `docs/bao_cao.docx`). Thí nghiệm của báo cáo dùng `config_v2.yaml` (Claude Haiku 5.5 qua `claude` CLI), kết quả ở `results_v2/`; cách tái lập nằm ở phụ lục của báo cáo.
