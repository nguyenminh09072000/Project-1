# Sinh Unit test tự động

Bản nháp nội dung slide. Mỗi slide có hai phần:

- **Trên slide:** nội dung hiển thị, giữ tối giản.
- **Ghi chú:** nội dung nói chi tiết, bám đúng những gì có trên slide.

Thời lượng dự kiến: **19,5 phút** (chưa tính hỏi đáp; các slide chuyển phần không tính giờ). Số liệu lấy từ [`docs/bao_cao.md`](../bao_cao.md) và `results_v2/`. Hình ở `docs/figures/` (có sẵn) và `docs/slides/figures/` (vẽ thêm bằng `docs/slides/make_figures.py`).

Mạch câu chuyện: Pynguin có điểm yếu → dùng LLM → LLM lại gặp khó khăn mới (test lỗi, oracle) → cách xử lý → insight khi dùng LLM sinh test trong project thực tế.

| Slide | Nội dung | Phút |
|---:|---|---:|
| 1 | Tên đề tài | 0,5 |
| 2 | Phân công | 0,5 |
| 3 | Bố cục bài trình bày | 0,5 |
| 4 | Chuyển phần: Đặt vấn đề | – |
| 5 | Tác vụ sinh unit test | 1 |
| 6 | Khó khăn và mục tiêu | 1 |
| 7 | Chuyển phần: Khảo sát phương pháp | – |
| 8 | Các phương pháp hiện có | 1 |
| 9 | Dữ liệu và chỉ số đánh giá | 1 |
| 10 | Baseline Pynguin | 1,5 |
| 11 | Chuyển phần: Cài đặt và thử nghiệm | – |
| 12 | Pipeline LLM và cấu hình | 1,5 |
| 13 | Test do LLM sinh có lỗi | 1,5 |
| 14 | Chuyển phần: Kết quả thực nghiệm | – |
| 15 | Kết quả tổng hợp | 1,5 |
| 16 | Đóng góp từng vòng, kiểm định | 1,5 |
| 17 | Chi phí, thời gian, độ ổn định | 1 |
| 18 | Thí nghiệm cài bug (oracle) | 1,5 |
| 19 | Ví dụ test hợp thức hóa bug | 1 |
| 20 | Hành trình khó khăn → insight | 1 |
| 21 | Ưu và nhược của LLM | 1 |
| 22 | Chuyển phần: Kết luận | – |
| 23 | Kết luận | 1 |
| 24 | Hỏi đáp | – |

---:|---|---:|
| 1 | Tên đề tài | 0,5 |
| 2 | Phân công | 1 |
| 3 | Tác vụ sinh unit test | 1 |
| 4 | Khó khăn và mục tiêu | 1 |
| 5 | Các phương pháp hiện có | 1 |
| 6 | Dữ liệu và chỉ số đánh giá | 1 |
| 7 | Baseline Pynguin | 1,5 |
| 8 | Pipeline LLM và cấu hình | 1,5 |
| 9 | Test do LLM sinh có lỗi | 1,5 |
| 10 | Kết quả tổng hợp | 1,5 |
| 11 | Đóng góp từng vòng, kiểm định | 1,5 |
| 12 | Chi phí, thời gian, độ ổn định | 1 |
| 13 | Thí nghiệm cài bug (oracle) | 1,5 |
| 14 | Ví dụ test hợp thức hóa bug | 1 |
| 15 | Hành trình khó khăn → insight | 1 |
| 16 | Ưu và nhược của LLM | 1 |
| 17 | Kết luận | 1 |
| 18 | Hỏi đáp | – |

---

## Slide 1. Tên đề tài

**Trên slide**

# Sinh Unit test tự động

Bùi Toàn Thắng · Nguyễn Nhật Minh · Nguyễn Thị Ngọc Huyền · Lê Văn Quân · Nguyễn Đình Hiếu

**Ghi chú** (0,5 phút)

- Chào thầy cô, nhóm em trình bày đề tài "Sinh Unit test tự động".
- Nhóm gồm 5 thành viên. Bài trình bày đi theo một câu chuyện: công cụ truyền thống làm được gì, gặp khó khăn gì, dùng LLM giải quyết ra sao, và khi dùng LLM thì phát sinh những khó khăn mới nào.

---

## Slide 2. Phân công công việc

**Trên slide**

| Họ và tên | MSHV | Công việc |
|---|---|---|
| Bùi Toàn Thắng | 20251192M | Pipeline LLM, tích hợp hệ thống |
| Nguyễn Nhật Minh | 20252093M | Hệ thống đánh giá (coverage, mutation) |
| Nguyễn Thị Ngọc Huyền | 20251330M | Baseline Pynguin, benchmark |
| Lê Văn Quân | 20252099M | Phân tích lỗi, vòng sửa lỗi |
| Nguyễn Đình Hiếu | 20261223M | Thí nghiệm cài bug, thống kê |

**Ghi chú** (0,5 phút)

Phân công theo mảng kỹ thuật của project, mỗi người đều có phần cài đặt riêng.

- **Thắng (nhóm trưởng):**
  - Thiết kế pipeline LLM 4 giai đoạn: `llm_generator`, `prompts`, backend gọi `claude` CLI.
  - Cấu hình Haiku 5.5.
  - Tích hợp các phần thành một hệ thống chạy được từ đầu đến cuối và tổng hợp báo cáo.
- **Minh:**
  - Hệ thống đánh giá: làm sạch test (bỏ test fail, flaky), đo coverage bằng coverage.py.
  - Engine mutation dùng worker thường trực, đối chiếu kết quả với mutmut gốc.
- **Huyền:**
  - Chuẩn bị benchmark (4 thư viện, 8 module).
  - Chạy baseline Pynguin 3 lần lặp, xử lý các vấn đề trên Windows như subprocess mode và giới hạn thời gian sinh assertion.
- **Quân:**
  - Phân loại lỗi trong test thô của LLM và Pynguin.
  - Vòng phản hồi sửa lỗi cho LLM.
- **Hiếu:**
  - Thí nghiệm cài bug để kiểm tra oracle.
  - Kiểm định thống kê Wilcoxon, Â12 và tính chi phí.

---

## Slide 3. Bố cục bài trình bày

**Trên slide**

1. Đặt vấn đề
2. Khảo sát phương pháp
3. Cài đặt và thử nghiệm
4. Kết quả thực nghiệm
5. Kết luận

**Ghi chú** (0,5 phút)

- **Đặt vấn đề:** vì sao cần sinh unit test, khó khăn và mục tiêu của đề tài.
- **Khảo sát phương pháp:** các phương pháp hiện có, dữ liệu và chỉ số đánh giá, baseline Pynguin.
- **Cài đặt và thử nghiệm:** pipeline LLM với Claude Haiku 5.5, cấu hình, và khó khăn gặp phải khi test do LLM sinh ra bị lỗi.
- **Kết quả thực nghiệm:** các số liệu theo thang đo, chi phí, thí nghiệm cài bug, ưu và nhược của LLM.
- **Kết luận:** đóng góp, hạn chế, hướng phát triển.

---

## Slide 4. Chuyển phần: Đặt vấn đề

**Trên slide**

# Đặt vấn đề

---

## Slide 5. Tác vụ: sinh unit test

**Trên slide**

Ba hình minh họa ở hàng trên, mỗi hình kèm một dòng mô tả:

1. Cửa sổ code có một dòng lỗi: sửa code có thể làm hỏng phần đang chạy tốt (lỗi hồi quy)
2. Danh sách kiểm tra trống, dấu hỏi: không có test thì không biết sửa có hỏng gì không
3. Đồng hồ: viết test tay tốn thời gian, nhiều dự án thiếu test

Hàng dưới: **Giải pháp:** sinh unit test tự động. Cho mã nguồn, ra bộ test chạy được

**Ghi chú** (1 phút)

- **Vấn đề:** phần mềm liên tục được sửa và mở rộng. Mỗi lần sửa có thể vô tình làm hỏng phần đang chạy tốt, gọi là lỗi hồi quy. Nếu không có test, lỗi này chỉ lộ ra khi người dùng gặp.
- **Unit test** kiểm tra từng hàm hoặc module nhỏ riêng lẻ. Sau mỗi lần sửa code, chạy bộ unit test sẽ cho biết ngay phần nào bị hỏng.
- Nhưng viết tay đầy đủ rất tốn thời gian: một module như `toolz.itertoolz` dài 1058 dòng, 363 câu lệnh, 180 nhánh. Vì vậy nhiều dự án thiếu test hoặc test không đủ.
- **Giải pháp:** sinh unit test tự động, đầu vào là mã nguồn, đầu ra là file test chạy được.

---

## Slide 6. Khó khăn và mục tiêu

**Trên slide**

Ba hình minh họa ở hàng trên, mỗi hình kèm một dòng mô tả:

1. Cửa sổ code có mọi dòng được phủ (✓), test PASS nhưng vẫn còn BUG: coverage cao nhưng không bắt được lỗi
2. Test sinh ra với `test_0`, `var_0`, `var_1` kèm dấu hỏi: test khó đọc, khó bảo trì
3. Đồng hồ 370 s và kết quả ba lần chạy khác nhau: chậm và không ổn định

Hàng dưới: **Mục tiêu:** đánh giá LLM (Claude Haiku 5.5) có giải quyết được các khó khăn này không, và LLM gặp khó khăn gì khi dùng trong thực tế

**Ghi chú** (1 phút)

- **Khó khăn 1:** công cụ truyền thống cho coverage cao nhưng test không thật sự kiểm tra, nên bug vẫn lọt qua.
- **Khó khăn 2:** test sinh ra có tên `test_0`, biến `var_0`, khó đọc và khó bảo trì.
- **Khó khăn 3:** chạy lâu, kết quả thay đổi giữa các lần chạy.
- **Mục tiêu và phạm vi:**
  - Không chỉ so sánh con số, mà còn tìm hiểu LLM gặp khó khăn gì (test lỗi, test sai oracle) và cách xử lý.
  - Phạm vi: 8 module của 4 thư viện Python mã nguồn mở, một model (Haiku 5.5). Nhóm không khẳng định kết quả đúng cho mọi model hay mọi dự án.

---

## Slide 7. Chuyển phần: Khảo sát phương pháp

**Trên slide**

# Khảo sát phương pháp

---

## Slide 8. Các phương pháp hiện có

**Trên slide**

Hai thẻ cạnh nhau, mỗi thẻ có tên phương pháp, hình sơ đồ cách hoạt động, và dòng Ưu, Nhược:

- **Pynguin (tìm kiếm tiến hóa):** chuỗi lời gọi ngẫu nhiên → lai ghép, đột biến → test
  - Ưu: miễn phí, chạy trên máy, coverage cao
  - Nhược: test khó đọc, bắt lỗi yếu
- **LLM (Claude Haiku 5.5):** mã nguồn → LLM đọc hiểu hàm → test
  - Ưu: hiểu ý nghĩa hàm, test dễ đọc
  - Nhược: test có thể lỗi, tốn chi phí API

**Ghi chú** (1 phút)

- **Pynguin 0.48** dùng thuật toán DynaMOSA. Nó tạo ngẫu nhiên chuỗi lời gọi hàm, lai ghép và đột biến để phủ thêm nhánh. Giá trị assert lấy từ kết quả chạy thực tế của code.
  - Ưu: không tốn phí API, chạy hoàn toàn trên máy, 99,2% test pass ngay.
  - Nhược: test khó đọc, mutation score thấp, thời gian không ổn định.
- **LLM** đọc mã nguồn và viết test như người viết.
  - Ưu: hiểu ý nghĩa hàm nên chọn đầu vào biên, đặt tên có nghĩa.
  - Nhược: có thể sinh test sai cú pháp hoặc sai kỳ vọng, phải trả phí, và mã nguồn phải gửi ra dịch vụ bên ngoài.
- Ngoài ra còn các công cụ sinh test cho Java như EvoSuite, Randoop. Nhóm không chạy các công cụ này vì benchmark là mã Python.

---

## Slide 9. Dữ liệu và chỉ số đánh giá

**Trên slide**

**Dữ liệu:** 8 module của 4 thư viện Python mã nguồn mở

`python-string-utils` · `flutils` · `toolz` · `boltons`

**Chỉ số**, mỗi chỉ số kèm một hình minh họa:

- Line coverage: các dòng code được chạy qua (✓) hay không (✗)
- Branch coverage: hai nhánh của một điều kiện `if`
- Mutation score: sửa `a == b` thành `a != b`, test fail thì mutant bị phát hiện

**Ghi chú** (1 phút)

- **Dữ liệu:** mã nguồn gốc của 4 thư viện, lấy từ PyPI ở phiên bản cố định: python-string-utils 1.0.0, flutils 0.7, toolz 1.0.0, boltons 25.0.0. Không dùng test có sẵn của thư viện để tránh lấy đáp án.
- **Line coverage:** tỉ lệ dòng mã được test chạy qua. **Branch coverage:** tỉ lệ nhánh (đúng/sai của điều kiện) được chạy qua. Đo bằng coverage.py.
- **Mutation score:** cố ý sửa nhỏ mã nguồn (đổi `==` thành `!=`, `and` thành `or`...) để tạo "mutant". Nếu bộ test fail thì mutant bị phát hiện. Mutation score là tỉ lệ mutant bị phát hiện, đo bằng mutmut 2.x. Chỉ số này cho biết test có thật sự kiểm tra hay chỉ chạy qua.
- Ba chỉ số bổ sung nhau: coverage cho biết test chạm tới đâu, mutation score cho biết test kiểm tra tốt đến đâu.
- Công bằng: mọi bộ test đi qua cùng một bước làm sạch (bỏ test fail, flaky) trước khi đo.

---

## Slide 10. Baseline Pynguin: coverage cao, kiểm tra yếu

**Trên slide**

| Line | Branch | Mutation |
|---:|---:|---:|
| 94,6% | 89,1% | **56,9%** |

```python
def test_1():
    var_0 = "\\uK]!p^"
    var_1 = strutils_.underscore_to_camel(text="s")
    assert var_1 == "s"
```

Tên test `test_N`, biến `var_N`

**Ghi chú** (1,5 phút)

- Pynguin chạy 300 giây tìm kiếm cho mỗi module, 3 seed khác nhau, trên 8 module.
- Line coverage 94,6% và branch coverage 89,1% rất cao, nhưng mutation score chỉ 56,9%. Nhiều dòng được chạy qua nhưng không được kiểm tra.
- Lý do: assert của Pynguin lấy từ chính kết quả chạy code, nên không phản ánh hành vi đúng.
- Khả năng đọc: 100% test tên `test_N`, 100% có biến tên vô nghĩa, 23,4% bị đánh dấu `xfail`, 23,7% không có assert. Ví dụ trên slide là test thật Pynguin sinh cho `flutils.strutils`.
- Thời gian: một số module mất gấp 2 lần ngân sách (`boltons.strutils` 615 giây, `string_utils.validation` 650 giây). Độ lệch chuẩn mutation score giữa 3 lần chạy là 7,3 điểm.
- Xử lý trên Windows: tắt subprocess mode vì tìm kiếm trên `boltons.strutils` chỉ được 4 vòng lặp (coverage 3%), và giới hạn thời gian sinh assertion (không giới hạn ước tính khoảng 2,8 giờ).

---

## Slide 11. Chuyển phần: Cài đặt và thử nghiệm

**Trên slide**

# Cài đặt và thử nghiệm

---

## Slide 12. Pipeline LLM

**Trên slide**

![Pipeline LLM 4 giai đoạn](figures/pipeline.png)

Claude Haiku 5.5 · effort medium · 3 lần lặp

**Ghi chú** (1,5 phút)

- Dùng LLM để giải quyết khó khăn của Pynguin. Pipeline có 4 giai đoạn, giai đoạn sau thêm phản hồi từ bước đo thực tế:
  1. **Sinh ban đầu (zero-shot):** đưa mã nguồn module, model viết file test.
  2. **+ Sửa lỗi:** chạy pytest, gửi traceback của test fail lại cho model, tối đa 3 vòng, test vẫn fail thì xóa.
  3. **+ Coverage:** đo coverage, gửi dòng và nhánh chưa phủ cho model viết thêm test.
  4. **Đầy đủ:** chạy mutation, gửi mutant còn sống cho model viết test để giết chúng.
- Mỗi giai đoạn lưu một bộ test riêng, nên một lần chạy cho ra 4 biến thể và so sánh được đóng góp của từng bước.
- **Cấu hình:**
  - Model Claude Haiku 5.5, effort medium.
  - Gọi qua `claude` CLI (tắt toàn bộ công cụ, thay system prompt), cấu hình trong `config_v2.yaml`.
  - 3 lần lặp trên 8 module, tổng 24 bộ test cho mỗi biến thể.
- Môi trường chạy: máy Windows. Pynguin và LLM chạy song song trên cùng một máy.

---

## Slide 13. Khó khăn mới: test do LLM sinh có lỗi

**Trên slide**

**0,5%** test fail ngay (21 / 4575)

2 lỗi cú pháp, mất cả file:

```text
def test_accumulate_passes_(accumulated, element)_order():
</br>
```

→ Chạy test, đưa lỗi lại cho model sửa

**Ghi chú** (1,5 phút)

- Bộ test thô của LLM zero-shot có 4575 test, chỉ 21 test fail ngay (0,5%), thấp hơn Pynguin (1,5%).
- Loại lỗi: 18 lỗi giá trị kỳ vọng không khớp, 2 lỗi cú pháp, 1 ngoại lệ không lường trước.
- Điều đáng lo là 2 lỗi cú pháp. Một lỗi cú pháp làm hỏng cả file, tức hơn một nghìn dòng test. Hai lỗi xảy ra ở `toolz.itertoolz` (module dài, 1058 dòng): một dòng `def test_accumulate_passes_(accumulated, element)_order():` và một dòng thừa `</br>`. Hậu quả: `toolz.itertoolz` zero-shot chỉ đạt trung bình 33,2% line coverage.
- Bài học: không thể dùng thẳng đầu ra của LLM mà không chạy kiểm tra.
- Cách xử lý: vòng sửa lỗi gửi traceback lại cho model. Trong các lần chạy, mọi lỗi đều hết sau một vòng sửa, tỉ lệ test pass lên 100%.
- Một số khó khăn khác khi làm: không có API key nên phải gọi qua CLI bằng gói thuê bao, hạn mức theo cửa sổ 5 giờ nên cần cơ chế bỏ qua module đã làm xong để chạy tiếp.

---

## Slide 14. Chuyển phần: Kết quả thực nghiệm

**Trên slide**

# Kết quả thực nghiệm

---

## Slide 15. Kết quả tổng hợp

**Trên slide**

![Chất lượng trung bình theo công cụ và giai đoạn](../figures/overall.png)

**Ghi chú** (1,5 phút)

Trung bình trên 8 module và 3 lần lặp (24 bộ test mỗi cột):

| | Line | Branch | Mutation | Test pass ngay |
|---|---:|---:|---:|---:|
| Pynguin | 94,6% | 89,1% | 56,9% | 99,2% |
| LLM zero-shot | 91,3% | 90,4% | 82,2% | 91,4% |
| LLM + sửa lỗi | 99,7% | 98,7% | 90,3% | 100% |
| LLM + coverage | 100% | 100% | 90,8% | 100% |
| LLM đầy đủ | 100% | 100% | 94,2% | 100% |

- Mutation score của LLM cao hơn Pynguin rõ rệt ngay từ zero-shot (82,2% so với 56,9%).
- Coverage của LLM đạt 100% sau vòng coverage, vượt Pynguin.
- LLM zero-shot thấp hơn ở line coverage (91,3%) chủ yếu vì 2 file bị lỗi cú pháp ở phần cài đặt.
- Test của LLM cũng dễ đọc hơn: không có tên `test_0`, không dùng `xfail`, mọi test đều có kiểm tra.

---

## Slide 16. Mỗi vòng phản hồi đóng góp gì

**Trên slide**

Bên trái là bốn ý, bên phải là biểu đồ đường mutation score theo giai đoạn (24 lượt, 22 lượt bỏ 2 file hỏng, và Pynguin):

- **Sửa lỗi:** cứu 2 file hỏng, không tăng chất lượng trung bình
- **Coverage:** line, branch lên 100%
- **Đầy đủ:** 94,2%, không dùng để so với Pynguin
- **So sánh công bằng:** 90,8% so với 56,9% (p = 0,0078)

**Ghi chú** (1,5 phút)

- **Sửa lỗi:** mutation score tăng từ 82,2% lên 90,3%, nhưng gần như toàn bộ mức tăng đến từ việc cứu 2 file hỏng. Nếu bỏ 2 lượt đó và so trên 22 lượt còn lại, mutation score chỉ từ 89,6% lên 89,8%. Giá trị chính của vòng sửa lỗi là chống thất bại toàn phần.
- **Coverage:** bổ sung phần còn thiếu, đưa line và branch coverage lên 100%.
- **Đầy đủ (mutation):** lên 94,2%, nhưng ở bước này model được cho xem đúng các mutant dùng để chấm. Con số không nên dùng để so với Pynguin.
- **So sánh công bằng** là giai đoạn "+ coverage": 90,8% so với 56,9%.
- **Kiểm định thống kê:** Wilcoxon signed-rank hai phía, ghép cặp theo module (8 module). Ở giai đoạn "+ coverage", mutation score hơn Pynguin 33,9 điểm, p = 0,0078, Â12 = 0,95. Từ giai đoạn "+ sửa lỗi" trở đi, cả ba chỉ số đều cao hơn Pynguin với p < 0,05. Mẫu chỉ có 8 module và chưa hiệu chỉnh cho so sánh nhiều lần, nên p-value chỉ mang tính tham khảo.

---

## Slide 17. Chi phí, thời gian, độ ổn định

**Trên slide**

| | Pynguin | LLM (+ coverage) |
|---|---:|---:|
| Thời gian / module | 370 s | 163 s |
| Số test / module | 45 | 221 |
| Độ lệch chuẩn mutation | 7,3 | 1,1 |
| Chi phí / module | 0 | 0,026 USD |

**Ghi chú** (1 phút)

- **Thời gian:** giai đoạn "+ coverage" mất trung bình 163 giây mỗi module, so với 370 giây của Pynguin. Cả hai đo trên cùng một máy có tải song song, nên chỉ để tham khảo.
- **Số test:** LLM sinh trung bình 221 test mỗi module, gấp khoảng 5 lần Pynguin (45). Coverage cao đi kèm chi phí đọc và duyệt lớn hơn.
- **Độ ổn định:** độ lệch chuẩn mutation score giữa 3 lần chạy chỉ 1,1 điểm với LLM + coverage, so với 7,3 điểm của Pynguin.
- **Chi phí:** giai đoạn "+ coverage" gọi trung bình 2 lượt và khoảng 41 nghìn token đầu ra mỗi module, quy đổi 0,0255 USD theo đơn giá khai báo trong `config_v2.yaml`. Thí nghiệm chạy bằng gói thuê bao nên không phát sinh tiền thật.

---

## Slide 18. Khó khăn lớn nhất: oracle

**Trên slide**

Bên trái là biểu đồ số phận của bug được cài (hợp thức hóa, phát hiện, không chạm tới). Bên phải là hình minh họa test pass nhưng khóa chặt hành vi sai của code có bug, kèm dòng "20 bug một dòng cài vào 5 module".

**Ghi chú** (1,5 phút)

- **Câu hỏi:** nếu code đã có bug và model coi code hiện tại là đúng thì test sinh ra có bắt được bug không?
- **Thiết kế:** cài 20 bug một dòng (đổi điều kiện, toán tử) vào bản sao của 5 module, cho từng công cụ sinh test từ code đã cài bug, không có vòng sửa. Mỗi bug có 3 kết quả:
  - **Phát hiện:** có test fail khi còn bug và pass khi sửa bug.
  - **Hợp thức hóa:** không phát hiện, nhưng có test pass khi còn bug và fail khi sửa bug, tức test khóa chặt hành vi sai.
  - **Không chạm tới:** không test nào phân biệt được.
- **Kết quả:**
  - Pynguin: phát hiện 0%, hợp thức hóa 70%. Điều này do thiết kế, vì assert lấy từ chính kết quả chạy code.
  - LLM tin vào code (prompt gốc coi code hiện tại là đúng): phát hiện 6,7%, hợp thức hóa 88,3%.
  - LLM tin vào tài liệu (prompt báo code có thể có bug, kỳ vọng lấy theo docstring và tên hàm): phát hiện 91,7%, hợp thức hóa 0%.
- **Báo động giả:** chạy lại các bộ test trên code đúng, prompt "tin vào code" fail 12,7% test, vì đã khóa chặt hành vi sai. Prompt "tin vào tài liệu" chỉ fail 0,9%.
- Chỉ đổi một đoạn prompt đã nâng tỉ lệ phát hiện bug từ 6,7% lên 91,7%.

---

## Slide 19. Ví dụ: test hợp thức hóa bug

**Trên slide**

`is_full_string` bị đổi `and` thành `or`

*Tin vào code:*

```python
def test_is_full_string_true_for_empty_string_due_to_short_circuit():
    assert is_full_string('') is True
```

*Tin vào tài liệu:*

```python
@pytest.mark.parametrize("value", ["", " ", "\t\n", None, 123])
def test_is_full_string_false_for_empty_blank_or_non_string(value):
    assert is_full_string(value) is False
```

**Ghi chú** (1 phút)

- Hàm gốc: `return is_string(input_string) and input_string.strip() != ''`. Bug cài vào: `and` thành `or`.
- Với prompt "tin vào code", model giải thích hành vi sai bằng cơ chế short-circuit rồi viết test khẳng định chuỗi rỗng là full string. Test pass trên code có bug, fail khi sửa bug.
- Với prompt "tin vào tài liệu", model dựa vào ý nghĩa của hàm: chuỗi rỗng, chuỗi toàn khoảng trắng, `None`, số đều phải trả `False`. Test fail trên code có bug, tức phát hiện được bug.
- Đáng chú ý: ở `string_utils.manipulation`, model nhận ra các điều kiện bị đảo và ghi ngay đầu file test rằng chúng "look inverted or otherwise defective", nhưng vẫn viết test khẳng định hành vi sai vì prompt yêu cầu như vậy. Nếu chỉ nhìn kết quả "tất cả test pass" thì cảnh báo này bị bỏ qua.

---

## Slide 20. Hành trình: khó khăn → insight

**Trên slide**

![Khó khăn, cách xử lý, kết quả](figures/story.png)

**Ghi chú** (1 phút)

- **Khó khăn 1:** Pynguin coverage cao nhưng mutation score chỉ 56,9%. LLM đọc hiểu hàm nên assert giá trị cụ thể, mutation score lên 90,8%.
- **Khó khăn 2:** test LLM sinh ra có lỗi, 2 file bị mất hoàn toàn vì lỗi cú pháp. Chạy pytest và đưa lỗi lại cho model sửa, đạt 100% test pass.
- **Khó khăn 3:** test hợp thức hóa bug, 88,3% bug bị khóa chặt. Đổi prompt sang "tin vào tài liệu", tỉ lệ phát hiện bug lên 91,7%.
- **Insight:** vấn đề lớn nhất của LLM không phải test không chạy được (chỉ 0,5% test fail ngay) mà là oracle. LLM không biết code đúng hay sai nếu không có nguồn kỳ vọng độc lập. Nguồn kỳ vọng đó phải đến từ đặc tả, docstring hoặc con người.

---

## Slide 21. Ưu và nhược của LLM sinh unit test

**Trên slide**

| Ưu | Nhược |
|---|---|
| Mutation score cao (90,8% so với 56,9%) | Test có thể lỗi, mất cả file |
| Test dễ đọc | Test hợp thức hóa bug |
| Ổn định giữa các lần chạy | Nhiều test cần duyệt |
| Nhanh hơn trên cùng máy | Mã gửi ra ngoài, test chạy không sandbox |

**Ghi chú** (1 phút)

- **Ưu:**
  - Mutation score 90,8% so với 56,9% của Pynguin.
  - Test dễ đọc: tên test có nghĩa, không có `xfail`, không có test thiếu assert.
  - Ổn định: độ lệch chuẩn mutation score 1,1 điểm so với 7,3 điểm.
  - Nhanh hơn: 163 giây so với 370 giây mỗi module (cùng máy, chỉ để tham khảo).
- **Nhược:**
  - Cần chạy và sửa lỗi vì có thể hỏng cả file (lỗi cú pháp).
  - Oracle: nếu prompt coi code là đúng thì bug bị hợp thức hóa (88,3%). "Mọi test đều pass" không có nghĩa code đúng.
  - Số test lớn (221 test mỗi module so với 45), cần người duyệt.
  - Rủi ro thực tế: mã nguồn phải gửi ra dịch vụ bên ngoài và test do AI sinh được thực thi trực tiếp, thí nghiệm này không có sandbox.

---

## Slide 22. Chuyển phần: Kết luận

**Trên slide**

# Kết luận

---

## Slide 23. Kết luận

**Trên slide**

**Đóng góp**

- Pipeline LLM 4 giai đoạn và hệ thống đánh giá cùng thang đo cho LLM và Pynguin
- Chỉ ra khó khăn khi dùng LLM sinh test: test lỗi, oracle

**Hạn chế**

- 8 module, 1 model
- Bug nhân tạo
- Mutation score chưa loại mutant tương đương

**Hướng phát triển**

- Thêm model và dự án; bug thật
- Sinh test từ đặc tả; chạy trong sandbox

**Ghi chú** (1 phút)

- **Đóng góp:**
  - Xây dựng pipeline LLM 4 giai đoạn với vòng phản hồi sửa lỗi, coverage, mutation.
  - Xây dựng hệ thống đánh giá dùng chung cho LLM và Pynguin: cùng bước làm sạch, cùng chỉ số, có kiểm định thống kê.
  - Chỉ ra khó khăn khi dùng LLM sinh test (test lỗi, oracle) và cách xử lý.
- **Hạn chế:**
  - Chỉ 8 module, một ngôn ngữ, một model. 4 thư viện đều công khai nên model có thể đã thấy khi huấn luyện, làm kết quả cao hơn thực tế.
  - Bug được cài là bug nhân tạo một dòng, ở hàm có docstring. Bug thật thường khó hơn và code thật thường thiếu tài liệu.
  - Mutation score không loại mutant tương đương.
  - Chất lượng test chỉ đo bằng chỉ số tĩnh, chưa có người đánh giá độc lập.
- **Hướng phát triển:**
  - Thêm model và dự án, thử với bug thật.
  - Sinh test từ đặc tả hoặc docstring để có nguồn kỳ vọng độc lập, người duyệt phần model đánh dấu đáng ngờ.
  - Chạy test do AI sinh trong sandbox.
  - So sánh thêm với EvoSuite (Java) dùng PIT.

---

## Slide 24. Hỏi đáp

**Trên slide**

# Cảm ơn thầy cô đã lắng nghe

**Ghi chú**

Sẵn sàng trả lời. Câu hỏi có thể gặp:

- *Vì sao so sánh mutation giai đoạn "đầy đủ" với Pynguin là không công bằng?* Vì model được xem đúng các mutant dùng để chấm.
- *Kết quả có đúng với thư viện không công khai không?* Chưa kiểm chứng, đây là hạn chế về rò rỉ dữ liệu huấn luyện.
- *Test do LLM sinh có đáng tin để dùng thẳng không?* Không. Cần chạy kiểm tra, sửa lỗi và để người duyệt, nhất là khi mục tiêu là tìm bug.
