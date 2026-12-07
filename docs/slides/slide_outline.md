# Sinh Unit test tự động

Bản nháp nội dung slide. Mỗi slide có hai phần:

- **Trên slide:** nội dung hiển thị, giữ tối giản.
- **Ghi chú:** nội dung nói chi tiết, bám đúng những gì có trên slide.

Thời lượng dự kiến: **19,5 phút** (chưa tính hỏi đáp; các slide chuyển phần không tính giờ). Số liệu lấy từ [`docs/bao_cao.md`](../bao_cao.md) và `results_v2/`. Hình ở `docs/figures/` (có sẵn) và `docs/slides/figures/` (vẽ thêm bằng `docs/slides/make_figures.py`).

Mạch câu chuyện: Pynguin có điểm yếu → dùng LLM → LLM lại gặp khó khăn mới (test lỗi, oracle) → cách xử lý → insight khi dùng LLM sinh test trong project thực tế.

| Slide | Nội dung | Phút |
|---:|---|---:|
| 1 | Tên đề tài | 0,5 |
| 2 | Phân công công việc | 0,5 |
| 3 | Bố cục bài trình bày | 0,5 |
| 4 | Chuyển phần: Đặt vấn đề | – |
| 5 | Vấn đề khi dự án không có unit test | 1 |
| 6 | Unit test là gì | 0,5 |
| 7 | Tại sao viết unit test bằng tay khó khăn | 0,5 |
| 8 | Khó khăn của sinh test tự động và mục tiêu | 1 |
| 9 | Chuyển phần: Khảo sát phương pháp | – |
| 10 | Các hướng sinh unit test tự động | 0,5 |
| 11 | Ngẫu nhiên: ghép chuỗi lời gọi, giữ chuỗi chạy được | 0,5 |
| 12 | Evolutionary search: tối ưu để phủ nhánh | 1 |
| 13 | LLM: đọc hiểu mã nguồn để viết test | 1 |
| 14 | Dữ liệu và chỉ số đánh giá | 1 |
| 15 | Chuyển phần: Cài đặt, thử nghiệm và kết quả | – |
| 16 | Phương pháp naive: đưa code cho LLM | 0,5 |
| 17 | Khó khăn mới: test do LLM sinh có lỗi | 1 |
| 18 | Pipeline LLM | 1 |
| 19 | Kết quả tổng hợp | 1,5 |
| 20 | Mỗi vòng phản hồi đóng góp gì | 1 |
| 21 | Tự động hóa và tốc độ | 1 |
| 22 | Oracle: test enshrine bug | 1 |
| 23 | Độ chính xác: tùy cách ra lệnh | 1 |
| 24 | Kiểm soát AI có trách nhiệm | 1 |
| 25 | Ưu và nhược của LLM sinh unit test | 0,5 |
| 26 | Đóng góp của đề tài | 1 |
| 27 | Hạn chế và hướng phát triển | 0,5 |
| 28 | Hỏi đáp | – |

---

## Slide 1. Tên đề tài

**Trên slide**

# Sinh Unit test tự động

Bùi Toàn Thắng · Nguyễn Nhật Minh · Nguyễn Thị Ngọc Huyền · Lê Văn Quân · Nguyễn Đình Hiếu

**Ghi chú** (0,5 phút)

- Chào thầy và các bạn, nhóm em trình bày đề tài "Sinh Unit test tự động".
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
3. Cài đặt, thử nghiệm và kết quả
4. Kết luận

**Ghi chú** (0,5 phút)

- **Đặt vấn đề:** vì sao cần unit test, unit test là gì, vì sao viết tay khó, khó khăn của công cụ sinh test tự động và mục tiêu của đề tài.
- **Khảo sát phương pháp:** các hướng sinh test tự động, Pynguin, LLM, dữ liệu và chỉ số đánh giá.
- **Cài đặt, thử nghiệm và kết quả:** phương pháp naive (đưa code cho LLM), test do LLM sinh bị lỗi, pipeline LLM với Claude Haiku 5.5, kết quả coverage và mutation, tốc độ và tự động hóa, độ chính xác (oracle, bug), kiểm soát AI, ưu và nhược.
- **Kết luận:** đóng góp, hạn chế, hướng phát triển.

---

## Slide 4. Chuyển phần: Đặt vấn đề

**Trên slide**

# Đặt vấn đề

---

## Slide 5. Vấn đề khi dự án không có unit test

**Trên slide**

Hình minh họa bằng code: sửa một hàm (vẫn đúng khi đứng riêng) làm hàm gọi đến nó bị lỗi:

- **Hàm được sửa:** `get_items(cart)` đổi từ trả về danh sách `[i for i in cart.items]` sang generator `(i for i in cart.items)` để tiết kiệm bộ nhớ
- **Hàm gọi đến nó:** `count_items(cart)` dùng `len(get_items(cart))`, dựa vào hành vi cũ
- **Kết quả:** lỗi `TypeError`

Dòng dưới: Sửa một chỗ, hỏng chỗ khác, không ai biết cho đến khi người dùng gặp lỗi

**Ghi chú** (1 phút)

- Ví dụ trên chỉ để minh họa cho một dự án bình thường: các hàm gọi lẫn nhau và ngầm dựa vào hành vi của nhau.
- Lập trình viên sửa `get_items` cho đỡ tốn bộ nhớ. Đứng riêng thì hàm vẫn đúng. Nhưng `count_items` dựa vào việc kết quả là một danh sách có `len()`, nên sau khi sửa thì báo lỗi `TypeError`. Đây gọi là regression bug: sửa một chỗ làm hỏng phần đang chạy tốt.
- Dự án không có unit test nên không có gì chạy lại để kiểm tra, không ai biết lỗi đang tồn tại.
- Lỗi chỉ lộ ra khi người dùng gặp, lúc đó đã muộn và khó tìm nguyên nhân.

---

## Slide 6. Unit test là gì

**Trên slide**

Khái niệm ở dòng trên, ví dụ ở hình bên dưới:

**Đoạn code nhỏ kiểm tra từng hàm riêng lẻ, chạy lại sau mỗi lần sửa code**

Hình minh họa một ví dụ cụ thể:

- **Hàm cần kiểm tra:** `is_adult(age)` trả về `age >= 18`
- **Unit test:** `assert is_adult(18) is True`, gọi hàm rồi so kết quả với kỳ vọng
- **Kết quả:** PASS (đúng kỳ vọng) hoặc FAIL (lệch kỳ vọng)

**Ghi chú** (0,5 phút)

- Unit test là một đoạn code nhỏ, kiểm tra từng hàm hoặc module nhỏ riêng lẻ.
- Ví dụ trên hình: `is_adult(age)` trả về `age >= 18`. Unit test gọi hàm với đầu vào 18, rồi so kết quả với kết quả mong đợi `True`. Khớp thì PASS, lệch thì FAIL.
- Chạy lại bộ unit test sau mỗi lần sửa code, test FAIL sẽ chỉ ra ngay hàm nào bị hỏng, nên regression bug ở slide trước được phát hiện trước khi người dùng gặp.

---

## Slide 7. Tại sao viết unit test bằng tay khó khăn

**Trên slide**

Ba hình minh họa ở hàng trên, mỗi hình kèm một dòng mô tả:

1. Cây điều kiện với nhiều nhánh, mỗi nhánh một test: module lớn có hàng trăm nhánh, mỗi nhánh cần test
2. Các đầu vào `""`, `None`, `0` đã nghĩ ra và `-1`, `"\n"`, `10**9` còn dấu hỏi: phải nghĩ ra nhiều trường hợp (biên, rỗng, ngoại lệ)
3. Code đổi, ba trong bốn test chuyển đỏ: code đổi thì test phải sửa theo, nên dễ bị bỏ qua

Hàng dưới: **Giải pháp:** sinh unit test tự động. Cho mã nguồn, ra bộ test chạy được

**Ghi chú** (0,5 phút)

- **Module lớn:** một module như `toolz.itertoolz` dài 1058 dòng, 363 câu lệnh, 180 nhánh. Mỗi nhánh cần ít nhất một test nên phải viết rất nhiều test.
- **Nhiều trường hợp:** với mỗi hàm, người viết phải tự nghĩ ra boundary value, chuỗi rỗng, `None`, ngoại lệ. Những trường hợp ít gặp dễ bị bỏ sót.
- **Bảo trì:** code đổi thì phải sửa test theo. Vì tốn công như vậy, nhiều dự án thiếu test hoặc test không đủ.
- **Giải pháp:** sinh unit test tự động, đầu vào là mã nguồn, đầu ra là file test chạy được.

---

## Slide 8. Khó khăn của sinh test tự động và mục tiêu

**Trên slide**

Ba hình minh họa ở hàng trên, mỗi hình kèm một dòng mô tả:

1. Cửa sổ code có mọi dòng được phủ (✓), test PASS nhưng vẫn còn BUG: coverage cao nhưng không bắt được lỗi
2. Test sinh ra với `test_0`, `var_0`, `var_1` kèm dấu hỏi: test khó đọc, khó bảo trì
3. Đồng hồ 370 s và kết quả ba lần chạy khác nhau: chậm và không ổn định

Hàng dưới: **Mục tiêu:** đánh giá LLM có giải quyết được các khó khăn này không, và LLM gặp khó khăn gì khi dùng trong thực tế

**Ghi chú** (1 phút)

- Ba khó khăn dưới đây là của công cụ sinh test tự động truyền thống, không phải của việc viết test thủ công (đã nêu ở slide trước).
- **Khó khăn 1:** công cụ truyền thống cho coverage cao nhưng test không thật sự kiểm tra, nên bug vẫn lọt qua.
- **Khó khăn 2:** test sinh ra có tên `test_0`, biến `var_0`, khó đọc và khó bảo trì.
- **Khó khăn 3:** chạy lâu, kết quả thay đổi giữa các lần chạy.
- **Mục tiêu và phạm vi:**
  - Không chỉ so sánh con số, mà còn tìm hiểu LLM gặp khó khăn gì (test lỗi, test sai oracle) và cách xử lý.
  - Phạm vi: 8 module của 4 thư viện Python mã nguồn mở, một model. Nhóm không khẳng định kết quả đúng cho mọi model hay mọi dự án.

---

## Slide 9. Chuyển phần: Khảo sát phương pháp

**Trên slide**

# Khảo sát phương pháp

---

## Slide 10. Các hướng sinh unit test tự động

**Trên slide**

Ba thẻ, mỗi thẻ một hình nhỏ, tên hướng và công cụ ví dụ:

- **Ngẫu nhiên:** Randoop (Java)
- **Evolutionary search:** EvoSuite (Java), Pynguin (Python)
- **LLM:** CodaMosa, ChatUniTest, CoverUp

Dải dưới: **Nhóm chọn so sánh:** Pynguin (tìm kiếm, cho Python) và LLM Claude Haiku 5.5

**Ghi chú** (0,5 phút)

- Có ba hướng chính: ngẫu nhiên, evolutionary search, và LLM. Ba slide tiếp theo trình bày từng hướng. Tên công cụ cần đối chiếu lại với tài liệu gốc trước khi nói.
- Nhóm chọn Pynguin đại diện cho tìm kiếm vì hỗ trợ Python, và Haiku 5.5 đại diện cho LLM vì chạy được bằng gói thuê bao.

---

## Slide 11. Ngẫu nhiên: ghép chuỗi lời gọi, giữ chuỗi chạy được

**Trên slide**

Dòng ví dụ: Randoop (Java). Hình minh họa, ít chữ:

- **Pool** các lời gọi và giá trị (`Stack()`, `push()`, `pop()`, `0`, `5`, `""`...) → xúc xắc **bốc ngẫu nhiên** → **nối thành chuỗi** các khối (`Stack()` → `push(5)` → `pop()`) → **chạy thử**
- Chạy được thì **giữ** (dấu ✓), lỗi thì **bỏ** (dấu ✗); chuỗi giữ lại quay về pool, lặp lại hàng nghìn lần

Hàng dưới: **Ưu:** đơn giản, nhanh; không cần hiểu mã nguồn. **Nhược:** không biết nhánh chưa phủ; bug bị coi là đúng

**Ghi chú** (0,5 phút)

- Một unit test thường là một chuỗi lời gọi: tạo đối tượng, gọi vài phương thức. Hướng ngẫu nhiên tự ghép các chuỗi này bằng cách bốc thăm, không cần hiểu mã nguồn.
- Trên hình: pool chứa các lời gọi và giá trị. Xúc xắc bốc ngẫu nhiên một hàm và đối số, nối vào chuỗi đang có, rồi chạy thử. Chuỗi chạy bình thường thì được giữ và quay về pool để làm nền cho các chuỗi sau; chuỗi ném lỗi hoặc trùng thì bỏ. Kết quả chạy thật là phản regressionết định chuỗi nào được giữ.
- Ví dụ: `Stack()` chạy được nên được giữ; nối thêm `push(5)` vẫn chạy được; nối thêm `pop()` vẫn chạy được. Chuỗi dài dần mà vẫn chạy được.
- **Ưu:** đơn giản, nhanh, sinh được rất nhiều test mà không cần hiểu mã nguồn.
- **Nhược:** không biết nhánh nào chưa được phủ nên coverage dễ chững ở các nhánh cần giá trị hiếm; assert lấy từ kết quả chạy thực tế nên nếu code có bug thì bug bị ghi nhận như hành vi đúng.
- Nhóm không chạy hướng này vì benchmark là mã Python; các nội dung về Randoop là mô tả chung, cần đối chiếu với tài liệu gốc.

---

## Slide 12. Evolutionary search: tối ưu để phủ nhánh

**Trên slide**

Dòng ví dụ: EvoSuite (Java), Pynguin (Python). Hình chỉ có một ví dụ cụ thể (sơ đồ tổng quan chuyển vào ghi chú):

- **Code cần phủ:** `checkout(cart, coupon)` có nhánh `return "discount"` chưa được phủ; cần giỏ có ≥ 3 món VÀ mã đúng là `SALE10`
- **Crossover:** parent A (đủ 3 món, sai mã `"xx"`) + parent B (đúng mã `"SALE10"`, thiếu món) → child lấy đầu của A và cuối của B, phủ nhánh
- **Mutation:** một test mới 2 món, đúng mã → thêm một lời gọi `cart.add("c")` (tô vàng) → đủ 3 món, phủ nhánh
- Chú giải màu: xanh lấy từ test A, cam lấy từ test B, vàng là phần mới do mutation

Hàng dưới: **Ưu:** nhắm tới nhánh chưa phủ; miễn phí, chạy trên máy. **Nhược:** kiểm tra yếu (assert từ kết quả chạy); test khó đọc, đổi theo seed

**Ghi chú** (1 phút)

- **Pynguin 0.48** dùng thuật toán evolutionary search DynaMOSA. Khác hướng ngẫu nhiên thuần túy, nó có mục tiêu: phủ càng nhiều nhánh của module càng tốt.
- **Ý tưởng tổng quan:** coi việc viết test phủ hết nhánh là một bài toán tìm kiếm có chấm điểm. Công cụ tự thử rất nhiều test, chạy chúng, xem nhánh nào đã phủ, giữ lại test tốt, rồi sửa các test đó để ra test mới; lặp lại cho đến khi phủ hết hoặc hết 300 giây mỗi module.
- Quy trình Pynguin (DynaMOSA): ① tạo ngẫu nhiên một tập test, mỗi test là một chuỗi lời gọi hàm; ② chạy test và đo nhánh đã phủ, với nhánh chưa phủ thì đo test đang gần hay xa điều kiện của nhánh đó; ③ giữ test phủ nhánh mới hoặc đến gần hơn; ④ tạo test mới bằng crossover và mutation; quay lại bước ②, hết thời gian thì ra bộ test.
- **Nhánh** là một đường đi trong code. Ví dụ trên hình: nhánh `return "discount"` chỉ chạy khi giỏ có ít nhất 3 món VÀ mã là `SALE10`; công cụ không đọc hiểu điều kiện này, nó chỉ biết nhánh chưa được phủ.
- **Crossover** ghép phần của hai parent. Test A thiết lập giỏ 3 món nhưng gọi sai mã; test B gọi đúng mã nhưng giỏ thiếu món, nên chưa vào được `if` ngoài. Ghép đầu của A với cuối của B được child phủ nhánh: ghép hai lời giải dang dở thành lời giải hoàn chỉnh.
- **Mutation** sửa nhẹ một test: đổi một giá trị, thêm hoặc bớt một lời gọi. Test có mã đúng nhưng mới 2 món; mutation thêm một lời gọi `cart.add("c")` nên đủ 3 món.
- Đây là chỗ LLM khác: LLM đọc điều kiện `len(cart.items) >= 3` và `coupon == "SALE10"` rồi viết thẳng test đúng, không cần nhiều vòng thử.
- Giá trị assert được lấy từ kết quả chạy thực tế của code.
- **Ưu:** nhắm tới nhánh chưa phủ nên dễ đạt coverage cao; không tốn phí API, chạy hoàn toàn trên máy.
- **Nhược:** kiểm tra yếu, vì assert lấy từ chính kết quả chạy code nên không phản ánh hành vi đúng: nhiều dòng được chạy qua nhưng không được kiểm tra. Test khó đọc (tên `test_N`, biến tên vô nghĩa). Kết quả đổi theo seed vì tìm kiếm có yếu tố ngẫu nhiên.
- Số liệu cụ thể chưa nêu ở đây, sẽ trình bày ở phần kết quả. Chỉ nói nếu được hỏi: line coverage 94,6%, branch 89,1% (8 module, 3 seed); mutation score 56,9%; 99,2% test pass ngay; 100% test tên `test_N`, 23,4% bị đánh dấu `xfail`, 23,7% không có assert; độ lệch chuẩn mutation score giữa 3 lần chạy 7,3 điểm; một số module mất gấp 2 lần ngân sách (`boltons.strutils` 615 giây, `string_utils.validation` 650 giây).
- Trên Windows phải tắt subprocess mode vì tìm kiếm trên `boltons.strutils` chỉ được 4 vòng lặp (coverage 3%), và giới hạn thời gian sinh assertion (không giới hạn ước tính khoảng 2,8 giờ).

---

## Slide 13. LLM: đọc hiểu mã nguồn để viết test

**Trên slide**

Dòng ví dụ: CodaMosa, ChatUniTest, CoverUp. Hình minh họa cách LLM sinh test:

- **Mã nguồn kèm mô tả:** `def is_even(n)` với docstring "Return True if n is even."
- **LLM đọc hiểu**, hiểu ý nghĩa của hàm
- **Test như người viết:** `test_is_even_zero` kiểm tra `is_even(0) is True`, `test_is_even_negative_odd` kiểm tra `is_even(-3) is False`

Hàng dưới: **Ưu:** hiểu ý nghĩa hàm, test dễ đọc; chọn boundary value có chủ đích. **Nhược:** test có thể sai cú pháp, sai kỳ vọng; tốn chi phí API, mã gửi ra ngoài

**Ghi chú** (1 phút)

- LLM nhận mã nguồn của module (kèm tên hàm và docstring) rồi viết file test như một người viết, thay vì tìm kiếm ngẫu nhiên.
- Vì hiểu ý nghĩa hàm nên LLM chọn được boundary value (số 0, số âm), đặt tên test có nghĩa và assert giá trị cụ thể theo ý nghĩa của hàm.
- **Ưu:** hiểu ý nghĩa hàm nên test dễ đọc, và chọn được boundary value có chủ đích.
- **Nhược:** có thể sinh test sai cú pháp hoặc sai kỳ vọng; phải trả phí API; mã nguồn phải gửi ra dịch vụ bên ngoài.
- Số liệu cụ thể chưa nêu ở đây, sẽ trình bày ở phần kết quả. Chỉ nói nếu được hỏi: mutation score 90,9% so với 57,0% của Pynguin (đo tuần tự, 8 module); 2/24 file bị mất hoàn toàn vì lỗi cú pháp.
- Các tên công cụ ở dòng ví dụ cần đối chiếu lại với tài liệu gốc; nhóm dùng Claude Haiku 5.5.

---

## Slide 14. Dữ liệu và chỉ số đánh giá

**Trên slide**

**Dữ liệu:** 8 module của 4 thư viện Python mã nguồn mở

`python-string-utils` · `flutils` · `toolz` · `boltons`

**Chỉ số**, mỗi chỉ số kèm một hình minh họa:

- Line coverage: các dòng code được chạy qua (✓) hay không (✗)
- Branch coverage: hai nhánh của một điều kiện `if`
- Mutation score: sửa `a == b` thành `a != b`, test fail thì mutant bị kill

**Ghi chú** (1 phút)

- **Dữ liệu:** mã nguồn gốc của 4 thư viện, lấy từ PyPI ở phiên bản cố định: python-string-utils 1.0.0, flutils 0.7, toolz 1.0.0, boltons 25.0.0. Không dùng test có sẵn của thư viện để tránh lấy đáp án.
- **Line coverage:** tỉ lệ dòng mã được test chạy qua. **Branch coverage:** tỉ lệ nhánh (đúng/sai của điều kiện) được chạy qua. Đo bằng coverage.py.
- **Mutation score:** cố ý sửa nhỏ mã nguồn (đổi `==` thành `!=`, `and` thành `or`...) để tạo "mutant". Nếu bộ test fail thì mutant bị kill. Mutation score là tỉ lệ mutant bị kill, đo bằng mutmut 2.x. Chỉ số này cho biết test có thật sự kiểm tra hay chỉ chạy qua.
- Ba chỉ số bổ sung nhau: coverage cho biết test chạm tới đâu, mutation score cho biết test kiểm tra tốt đến đâu.
- Công bằng: mọi bộ test đi qua cùng một bước làm sạch (bỏ test fail, flaky) trước khi đo.

---

## Slide 15. Chuyển phần: Cài đặt, thử nghiệm và kết quả

**Trên slide**

# Cài đặt, thử nghiệm và kết quả

---

## Slide 16. Phương pháp naive: đưa code cho LLM

**Trên slide**

Dòng nhỏ: Còn gọi là zero-shot. Hình minh họa:

- **Mã nguồn** `module.py` → **một lời nhắc** "Viết file test pytest cho module này" → **LLM** (một lần gọi) → **`test_module.py`** (dùng luôn)
- **Không làm gì thêm:** ✗ chạy thử test, ✗ sửa lỗi, ✗ đo coverage

Dải dưới: Một lần gọi, không kiểm tra, dùng luôn kết quả

**Ghi chú** (0,5 phút)

- Cách làm naive nhất khi dùng LLM: đưa nguyên mã nguồn của module cho LLM, bảo nó viết file test, rồi dùng luôn. Chỉ một lần gọi, không chạy thử, không sửa, không đo coverage. Cách này còn gọi là zero-shot.
- Lời nhắc trong dự án gồm: vai trò (kỹ sư test Python viết test pytest), vài quy tắc (test xác định, tên test rõ ràng, dùng assert chính xác), mã nguồn có đánh số dòng, và yêu cầu phủ mọi hàm, mọi nhánh với assert đủ mạnh để phát hiện thay đổi nhỏ.
- Lời nhắc coi mã hiện tại là đúng (regression test), nên kỳ vọng được viết theo đúng những gì code đang trả về. Điều này liên quan đến vấn đề oracle ở phần sau.
- Đây là mốc xuất phát: các slide sau cho thấy cách này gặp vấn đề gì và pipeline được thêm những bước nào để chữa.

---

## Slide 17. Khó khăn mới: test do LLM sinh có lỗi

**Trên slide**

Dòng nhỏ: Kết quả của phương pháp naive (zero-shot)

**0,5%** test fail ngay (21 / 4575)

2 lỗi cú pháp, mất cả file:

```text
def test_accumulate_passes_(accumulated, element)_order():
```

Lỗi 1: tên hàm bị chèn tham số vào giữa.

```text
</br>
```

Lỗi 2: model chèn thẻ HTML thừa vào file test.

Dải dưới: Không dùng thẳng đầu ra của LLM mà không chạy kiểm tra

**Ghi chú** (1 phút)

- Đây là kết quả của phương pháp naive ở slide trước (đưa code, nhận test, dùng luôn). Bộ test thô của LLM zero-shot có 4575 test, chỉ 21 test fail ngay (0,5%), thấp hơn Pynguin (1,5%).
- Loại lỗi: 18 lỗi giá trị kỳ vọng không khớp, 2 lỗi cú pháp, 1 ngoại lệ không lường trước.
- Điều đáng lo là 2 lỗi cú pháp. Một lỗi cú pháp làm hỏng cả file, tức hơn một nghìn dòng test. Hai lỗi xảy ra ở `toolz.itertoolz` (module dài, 1058 dòng): một dòng `def test_accumulate_passes_(accumulated, element)_order():` và một dòng thừa `</br>`. Hậu quả: `toolz.itertoolz` zero-shot chỉ đạt trung bình 33,2% line coverage.
- Bài học: không thể dùng thẳng đầu ra của LLM mà không chạy kiểm tra.
- Cách xử lý được trình bày ở slide tiếp theo: chạy test rồi gửi lỗi lại cho model sửa.
- Một số khó khăn khác khi làm: không có API key nên phải gọi qua CLI bằng gói thuê bao, hạn mức theo cửa sổ 5 giờ nên cần cơ chế bỏ qua module đã làm xong để chạy tiếp.

---

---

## Slide 18. Pipeline LLM

**Trên slide**

Dòng trên: Giai đoạn 1 là phương pháp naive; giai đoạn + Sửa lỗi chữa các lỗi vừa thấy

Hình bốn cột, mỗi giai đoạn một cảnh minh họa (trước → phản hồi → sau):

- **① Sinh ban đầu (zero-shot):** code → LLM → file test "?" (một lần gọi, chưa biết chạy được không)
- **② + Sửa lỗi:** danh sách test có ✗ → "traceback → LLM" → tất cả ✓ (tối đa 3 vòng)
- **③ + Coverage:** các dòng chưa phủ đánh dấu `>>` → "dòng chưa phủ → LLM", viết thêm test → thanh phủ đầy
- **④ + Mutation:** ba mutant "survived" → "mutant survived → LLM" → ba mutant "✓ killed"

Claude Haiku 5.5 · effort medium · 3 lần lặp

**Ghi chú** (1 phút)

- Pipeline này là cách chữa các khó khăn đã thấy: giai đoạn "+ Sửa lỗi" chữa chính các lỗi test ở slide trước (gửi lỗi lại cho model sửa; trong các lần chạy mọi lỗi đều hết sau một vòng sửa). Dùng LLM cũng là để giải quyết khó khăn của Pynguin. Pipeline có 4 giai đoạn, giai đoạn sau thêm phản hồi từ bước đo thực tế:
  1. **Sinh ban đầu (zero-shot):** chính là phương pháp naive ở hai slide trước: đưa mã nguồn module, model viết file test.
  2. **+ Sửa lỗi:** chạy pytest, gửi traceback của test fail lại cho model, tối đa 3 vòng, test vẫn fail thì xóa.
  3. **+ Coverage:** đo coverage, gửi dòng và nhánh chưa phủ cho model viết thêm test.
  4. **Đầy đủ:** chạy mutation, gửi surviving mutant cho model viết test để kill chúng.
- Mỗi giai đoạn lưu một bộ test riêng, nên một lần chạy cho ra 4 biến thể và so sánh được đóng góp của từng bước.
- **Cấu hình:**
  - Model Claude Haiku 5.5, effort medium.
  - Gọi qua `claude` CLI (tắt toàn bộ công cụ, thay system prompt), cấu hình trong `config_v2.yaml`.
  - 3 lần lặp trên 8 module, tổng 24 bộ test cho mỗi biến thể.
- Môi trường chạy: máy Windows. Pynguin và LLM chạy song song trên cùng một máy.

---

---

## Slide 19. Kết quả tổng hợp

**Trên slide**

Biểu đồ cột Line, Branch coverage và Mutation score của Pynguin và bốn giai đoạn LLM. Chú thích: chạy song song trên cùng một máy.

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
- **Lưu ý, nói riêng (không có trên slide):** ở giai đoạn "LLM đầy đủ", model được cho xem đúng các mutant dùng để chấm điểm, nên mutation score 94,2% không dùng để so với Pynguin. So sánh công bằng là giai đoạn "+ coverage", vì ở đó model chỉ nhận phản hồi về dòng và nhánh chưa phủ, tương đương thông tin dẫn hướng của Pynguin.
- Số liệu ở slide này lấy từ lần chạy song song (Pynguin và LLM chạy cùng lúc trên cùng một máy). Lần chạy tuần tự ở slide "Tự động hóa và tốc độ" cho số hơi khác (mutation 90,9% so với 57,0%, 171 s so với 362 s mỗi module) nhưng cùng kết luận.
- Test của LLM cũng dễ đọc hơn: không có tên `test_0`, không dùng `xfail`, mọi test đều có kiểm tra.

---

## Slide 20. Mỗi vòng phản hồi đóng góp gì

**Trên slide**

Bên trái là bốn ý, bên phải là biểu đồ đường mutation score theo giai đoạn (24 lượt, 22 lượt bỏ 2 file hỏng, và Pynguin):

- **Sửa lỗi:** cứu 2 file hỏng; mutation score chỉ tăng 0,2 điểm trên 22 lượt còn lại
- **Coverage:** line, branch lên 100%
- **Đầy đủ:** mutation score lên 94,2%
- **So sánh công bằng:** 90,8% so với 56,9% (p = 0,0078)

**Ghi chú** (1 phút)

- **Sửa lỗi:** mutation score tăng từ 82,2% lên 90,3%, nhưng gần như toàn bộ mức tăng đến từ việc cứu 2 file hỏng. Nếu bỏ 2 lượt đó và so trên 22 lượt còn lại, mutation score chỉ từ 89,6% lên 89,8%. Giá trị chính của vòng sửa lỗi là chống thất bại toàn phần.
- **Coverage:** bổ sung phần còn thiếu, đưa line và branch coverage lên 100%.
- **Đầy đủ (mutation):** lên 94,2%, nhưng ở bước này model được cho xem đúng các mutant dùng để chấm. Con số không nên dùng để so với Pynguin.
- **So sánh công bằng** là giai đoạn "+ coverage": 90,8% so với 56,9%.
- **Kiểm định thống kê:** Wilcoxon signed-rank hai phía, ghép cặp theo module (8 module). Ở giai đoạn "+ coverage", mutation score hơn Pynguin 33,9 điểm, p = 0,0078, Â12 = 0,95. Từ giai đoạn "+ sửa lỗi" trở đi, cả ba chỉ số đều cao hơn Pynguin với p < 0,05. Mẫu chỉ có 8 module và chưa hiệu chỉnh cho so sánh nhiều lần, nên p-value chỉ mang tính tham khảo.

---

## Slide 21. Tự động hóa và tốc độ

**Trên slide**

Bảng so sánh Pynguin và AI + coverage, chạy tuần tự: 362 s so với 171 s mỗi module; mutation 57,0% so với 90,9%; 45 so với 201 test; đạt ngưỡng 1/8 so với 7/8 module. Dưới bảng, ba kết luận cùng một khuôn "Nhãn: số chính (ghi chú)":

- **Tốc độ:** giảm 53% thời gian sinh (362 s → 171 s mỗi module)
- **Tự động hóa:** 99,6% test pass gate ngay lần đầu (87,6% nếu tính 2 file bị mất)
- **Tự phục hồi:** lỗi từ 37 về 0 (sau vòng sửa lỗi)

**Ghi chú** (1 phút)

- Đo tuần tự, mỗi lần một tiến trình, trên 8 module; thời gian sinh giảm 53%; khoảng tin cậy 95% là 36 đến 63% (không có trên slide, chỉ nói nếu được hỏi). Số 370 s và 163 s đo ở lần chạy song song nên chỉ để tham khảo.
- 99,6% test pass gate ngay lần đầu, tính trên số test thu thập được. Nếu tính cả khoảng 624 test (ước lượng) nằm trong 2 file bị mất hoàn toàn vì lỗi cú pháp thì còn 87,6%. Hai file đó chính là lý do cần vòng sửa lỗi. 37 lỗi ban đầu về 0 sau vòng tự sửa. Các số này lấy từ lần chạy giai đoạn 1; lần đo tuần tự không gặp lỗi cú pháp nào.
- Mẫu 192 test AI được model rà soát chỉ đọc tài liệu: 46% chưa được xác nhận tự động, nên cần người ký duyệt khi dùng thật.
- Độ ổn định (lấy từ lần chạy song song): độ lệch chuẩn mutation score giữa 3 lần chạy là 1,1 điểm với LLM + coverage so với 7,3 điểm của Pynguin.
- Chi phí: giai đoạn "+ coverage" gọi trung bình 2 lượt và khoảng 41 nghìn token đầu ra mỗi module, quy đổi khoảng 0,026 USD theo đơn giá khai báo. Thí nghiệm chạy bằng gói thuê bao nên không phát sinh tiền thật.
- So với người viết tay: trên slide ghi là ước tính theo giả định 2 đến 10 phút mỗi test, tức 7 đến 34 giờ cho 201 test. Nói rõ khi trình bày: đây không phải số đo, nhóm không có người làm mốc.

---

## Slide 22. Oracle: test enshrine bug

**Trên slide**

Khối code của hàm trong thư viện `python-string-utils`, giữ nguyên docstring tiếng Anh:

- `def is_full_string(input_string: Any) -> bool:` với docstring "Check if a string is not empty (it must contains at least one non space character)." và ba ví dụ `is_full_string('')`, `is_full_string(' ')` (returns false) và `is_full_string('hello')` (returns true)
- Dòng gốc (đỏ): `return is_string(input_string) and input_string.strip() != ''`
- Dòng đã cài bug (xanh): `return is_string(input_string) or  input_string.strip() != ''`

Rồi hai test, mỗi test kèm kết quả:

- **Tin vào code:** `assert is_full_string('') is True` → pass trên code có bug: enshrine bug
- **Tin vào tài liệu:** `assert is_full_string(value) is False` với `""`, `" "`, `"\t\n"`, `None`, `123` → fail trên code có bug: phát hiện được bug

**Ghi chú** (1 phút)

- **Vấn đề oracle:** nếu code đã có bug và model coi code hiện tại là đúng thì test sinh ra có bắt được bug không? Oracle là nguồn cho biết kết quả đúng; nếu lấy từ chính code có bug thì test sẽ khóa chặt hành vi sai.
- **Ba kết cục** khi cài một bug vào code: detected (có test fail khi còn bug, pass khi sửa bug), enshrined (test pass khi còn bug và fail khi sửa bug, tức khóa chặt hành vi sai), missed (không test nào phân biệt được). Số đo ở slide sau.
- Ví dụ: hàm gốc `return is_string(input_string) and input_string.strip() != ''`. Bug cài vào: `and` thành `or`. Docstring trên slide giữ nguyên văn tiếng Anh (lấy từ `benchmarks/src/python-string-utils/string_utils/validation.py`, rút bớt phần tham số). Docstring cho biết chuỗi rỗng và chuỗi toàn khoảng trắng phải trả `False`; với `or`, chuỗi rỗng lại trả `True`.
- Với prompt "tin vào code", model giải thích hành vi sai bằng cơ chế short-circuit rồi viết test khẳng định chuỗi rỗng là full string. Test pass trên code có bug, fail khi sửa bug.
- Với prompt "tin vào tài liệu", model dựa vào ý nghĩa của hàm: chuỗi rỗng, chuỗi toàn khoảng trắng, `None`, số đều phải trả `False`. Test fail trên code có bug, tức phát hiện được bug.
- Đáng chú ý: ở `string_utils.manipulation`, model nhận ra các điều kiện bị đảo và ghi ngay đầu file test rằng chúng "look inverted or otherwise defective", nhưng vẫn viết test khẳng định hành vi sai vì prompt yêu cầu như vậy. Nếu chỉ nhìn kết quả "tất cả test pass" thì cảnh báo này bị bỏ qua.

---

## Slide 23. Độ chính xác: tùy cách ra lệnh

**Trên slide**

Biểu đồ cột chồng số phận của bug được cài (detected, enshrined, missed) cho Pynguin, AI tin code, AI tin tài liệu, AI kiểu TDD; hai con số 92% (tin tài liệu) và 5% (tin code). Chú thích: Pynguin 44 bug, AI 68 bug, 8 module.

Chú thích dưới biểu đồ định nghĩa ba loại và nêu số bug:

- **Detected:** có test fail trên code có bug và pass trên code đã sửa
- **Enshrined:** test pass trên code có bug và fail trên code đã sửa (khóa chặt hành vi sai)
- **Missed:** không test nào phân biệt được code có bug và code đã sửa
- Pynguin: 44 bug; AI: 68 bug, 8 module. Tin tài liệu: thấy cả code và tài liệu; kiểu TDD: chỉ thấy tài liệu

**Ghi chú** (1 phút)

- 68 bug một dòng ở 8 module cho AI (Pynguin chỉ chạy trên 44 bug). "Không chạm tới" là phần còn lại: 27% (Pynguin), 3% (tin code), 7% (tin tài liệu), 28% (kiểu TDD).
- Pynguin 0% detected, 73% enshrined. AI tin vào code: 5% detected, 92% enshrined. AI thấy code và tài liệu, tin tài liệu: 92% detected, false alarm 1,5%.
- Kiểu TDD, chỉ thấy chữ ký và docstring, không thấy cài đặt: 72% detected, 0% enshrined.
- Cùng model và cùng code, chỉ đổi cách ra lệnh. Coverage cao không đo được độ chính xác: Pynguin phủ 94% dòng nhưng bắt 0 bug.

---

## Slide 24. Kiểm soát AI có trách nhiệm

**Trên slide**

Bảng ba cột "Rủi ro của AI | Lớp | Việc làm":

- Lộ khóa, token khi gửi mã ra ngoài → **Dữ liệu vào**: quét bí mật trước khi gửi
- Test AI chạy trên máy thật gây hại → **Sandbox**: restricted process, không phải container
- Test chứa thao tác nguy hiểm → **Static analysis**: chặn lệnh hệ thống, mạng, xóa file
- Test chất lượng thấp lọt vào bộ chính thức → **Quality gate**: loại flaky test, test không kiểm tra, test trùng
- Assert sai, enshrine bug → **Automated review**: model (LLM) chỉ đọc tài liệu; phần ngờ vực bị quarantine
- Không biết test nào do AI viết → **Provenance**: ghi model, prompt, ngày vào file test

Bốn con số: 32/32 test xấu bị chặn sau khi vá 4 ca lọt ở lần chạy đầu; 17/32 khi chỉ dùng static analysis; 0/2 test tốt bị chặn nhầm; 0 thao tác nguy hiểm do AI sinh. Chú thích: bộ thử 34 ca tự tạo; mã gọi `ctypes` lọt sandbox, chỉ static analysis chặn được.

**Ghi chú** (1 phút)

- Năm lớp đầu chạy bằng mã (quét mẫu bí mật, giới hạn tài nguyên của tiến trình, phân tích AST, ngưỡng và chạy lặp, ghi nhật ký), không dùng AI. Riêng lớp Automated review dùng một model (LLM) ở ngữ cảnh riêng: chỉ thấy chữ ký và docstring, không thấy code và không thấy lời nhắc sinh test; đã hiệu chỉnh trên tập test có nhãn (độ nhạy 69%, dương giả 2,4%, precision 96,7%). Model này cùng họ với model sinh test nên có thể mắc cùng thiên lệch.
- Nguyên tắc: AI đề xuất, máy kiểm tra, phần không chắc chắn bị quarantine và báo cáo cho người duyệt.
- Bộ thử 34 ca do nhóm tự tạo (32 xấu, 2 tốt). Lần chạy đầu để lọt 4 ca (`os.open` mức thấp, đọc biến môi trường chứa khóa, flaky test theo thời gian, `assert True` bị tính là có kiểm tra); sau khi vá mới chặn đủ 32/32 và không chặn nhầm 2 test tốt. Vì bộ thử do nhóm tự tạo và đã vá theo kết quả, 32/32 không chứng minh hệ thống chặn được mọi test xấu.
- Từng lớp riêng lẻ đều có lỗ hổng: static analysis một mình chỉ chặn 17/32, các quality gate 30/32, sandbox ngăn được tác hại ở 17/18 ca. Vì vậy phải xếp nhiều lớp.
- Sandbox là restricted process chứ không phải container, nên mã gọi thẳng thư viện hệ thống như `ctypes` không bị sandbox chặn mà chỉ bị static analysis chặn.
- Kiểm toán 24×5 bộ test đã sinh: AI không sinh thao tác nguy hiểm nào; rủi ro nằm ở logic (oracle), không ở mã độc.

---

## Slide 25. Ưu và nhược của LLM sinh unit test

**Trên slide**

Hai thẻ gạch đầu dòng:

**Ưu**

- Mutation score cao (90,9% so với 57,0%)
- Test dễ đọc
- Ổn định hơn sau vòng sửa lỗi
- Nhanh hơn 53% (đo tuần tự)

**Nhược**

- Test có thể lỗi, mất cả file
- Test enshrine bug
- Nhiều test cần duyệt
- Mã gửi ra ngoài, test chạy không sandbox

**Ghi chú** (0,5 phút)

- **Ưu:** mutation score 90,9% so với 57,0% của Pynguin; test dễ đọc (tên có nghĩa, không `xfail`, không thiếu assert); ổn định hơn sau vòng sửa lỗi; thời gian sinh giảm 53% khi đo tuần tự.
- **Nhược:** cần chạy và sửa lỗi vì có thể hỏng cả file; oracle: khi tin code thì 92% bug bị enshrine, "mọi test đều pass" không có nghĩa code đúng; số test lớn (201 test mỗi module so với 45) nên cần người duyệt; mã nguồn phải gửi ra dịch vụ bên ngoài và test AI sinh chạy trực tiếp, thí nghiệm này không có sandbox container.

---

## Slide 26. Đóng góp của đề tài

**Trên slide**

Sáu đóng góp, mỗi đóng góp một gạch đầu dòng kèm một số liệu:

- **Pipeline LLM 4 giai đoạn:** sinh ban đầu, sửa lỗi, bổ sung coverage, mutation; mỗi giai đoạn lưu bộ test riêng để đo đóng góp. **Mutation score 90,9% so với 57,0% của Pynguin**
- **Hệ thống đánh giá dùng chung cho LLM và Pynguin:** cùng bước làm sạch test, cùng chỉ số coverage và mutation, có kiểm định thống kê. **8 module của 4 thư viện**
- **Khó khăn về test lỗi:** sinh trực tiếp có thể làm mất cả file test vì lỗi cú pháp; vòng sửa lỗi khôi phục đủ. **2/24 file bị mất**
- **Khó khăn về oracle:** cùng model và cùng code, đổi cách ra lệnh thì khả năng bắt bug thay đổi hẳn. **92% khi tin tài liệu, 5% khi tin code**
- **Tăng tốc:** thời gian sinh test mỗi module giảm khi dùng pipeline. **Giảm 53% (362 s → 171 s)**
- **Khung kiểm soát AI nhiều lớp:** chặn test nguy hiểm và test xấu bằng sandbox, static analysis, quality gate, automated review. **Chặn 32/32 test xấu**

**Ghi chú** (1 phút)

- **Pipeline:** bốn giai đoạn với vòng phản hồi sửa lỗi, coverage, mutation; một lần chạy cho ra bốn bộ test để so sánh đóng góp từng bước. Mutation score 90,9% so với 57,0% là giai đoạn "+ coverage" so với Pynguin, đo tuần tự trên 8 module.
- **Hệ thống đánh giá:** áp dụng cùng quy trình làm sạch (bỏ test fail, flaky), cùng chỉ số coverage (coverage.py) và mutation (mutmut), kiểm định Wilcoxon ghép cặp theo module; 3 lần lặp.
- **Test lỗi:** hai file bị mất hoàn toàn ở `toolz.itertoolz` vì lỗi cú pháp; vòng sửa lỗi khôi phục cả hai.
- **Oracle:** bắt 92% bug khi model được báo code có thể sai và tin tài liệu, chỉ 5% khi coi code là đúng; khi tin code thì 92% bug bị enshrine.
- **Tăng tốc:** giảm 53% thời gian sinh (đo tuần tự); khoảng tin cậy 95% là 36 đến 63%, chỉ nói nếu được hỏi.
- **Khung kiểm soát:** bộ thử 34 ca tự tạo, chặn đủ 32 ca xấu sau khi vá 4 ca lọt ở lần chạy đầu, không chặn nhầm 2 test tốt.

---

## Slide 27. Hạn chế và hướng phát triển

**Trên slide**

Hai thẻ gạch đầu dòng:

**Hạn chế**

- Phạm vi hẹp: 8 module của 4 thư viện, một ngôn ngữ, một model
- Bug nhân tạo: 68 bug một dòng, ở hàm có docstring; bug thật khó hơn và code thật thường thiếu tài liệu
- Rò rỉ dữ liệu huấn luyện: 4 thư viện công khai, model có thể đã thấy
- Mutation score không loại mutant tương đương
- Chưa có người đánh giá độc lập; sandbox là restricted process, chưa phải container

**Hướng phát triển**

- Thêm model, dự án và bug thật
- Người duyệt phần test chưa được xác nhận tự động
- Chạy test AI sinh trong container thay cho restricted process
- Sinh test từ đặc tả hoặc docstring để có nguồn kỳ vọng độc lập
- So sánh thêm với EvoSuite (Java) dùng PIT

**Ghi chú** (0,5 phút)

- **Hạn chế:**
  - Chỉ 8 module, một ngôn ngữ, một model. 4 thư viện đều công khai nên model có thể đã thấy khi huấn luyện, làm kết quả cao hơn thực tế.
  - Bug được cài là bug nhân tạo một dòng, ở hàm có docstring (68 bug). Bug thật thường khó hơn và code thật thường thiếu tài liệu.
  - Mutation score không loại mutant tương đương.
  - Chất lượng test chỉ đo bằng chỉ số tĩnh, chưa có người đánh giá độc lập. Sandbox là restricted process, không phải container.
- **Hướng phát triển:**
  - Thêm model và dự án, thử với bug thật.
  - Người duyệt phần khoảng 46% test chưa được xác nhận tự động (mẫu 192 test).
  - Chạy test do AI sinh trong container thay cho restricted process.
  - Sinh test từ đặc tả hoặc docstring để có nguồn kỳ vọng độc lập; so sánh thêm với EvoSuite (Java) dùng PIT.

---

## Slide 28. Hỏi đáp

**Trên slide**

# Cảm ơn thầy và các bạn đã chú ý lắng nghe

**Ghi chú**

Sẵn sàng trả lời. Câu hỏi có thể gặp:

- *Vì sao so sánh mutation giai đoạn "đầy đủ" với Pynguin là không công bằng?* Vì model được xem đúng các mutant dùng để chấm.
- *Kết quả có đúng với thư viện không công khai không?* Chưa kiểm chứng, đây là hạn chế về rò rỉ dữ liệu huấn luyện.
- *Test do LLM sinh có đáng tin để dùng thẳng không?* Không. Cần chạy kiểm tra, sửa lỗi và để người duyệt, nhất là khi mục tiêu là tìm bug.
