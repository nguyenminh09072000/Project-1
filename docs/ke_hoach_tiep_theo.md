# Kế hoạch giai đoạn tiếp theo: định lượng lợi ích của AI và kiểm soát AI có trách nhiệm

Tài liệu này là kế hoạch mở rộng project "Sinh Unit test tự động" sau khi đã có báo cáo và slide (26 slide, đã nằm trong `main`). Mục tiêu:

1. **Định lượng lợi ích của AI (LLM)** bằng số đo thực tế trên ba trục: **mức độ tự động hóa (%)**, **tốc độ cải thiện (%)**, **độ chính xác**.
2. **Nhấn mạnh kiểm soát:** mọi phần việc do AI làm đều đi qua cơ chế kiểm soát, và có số đo cho thấy cơ chế đó hoạt động.
3. **Kết luận có insight kèm số cụ thể,** rút ra từ dữ liệu đo.

**Nguyên tắc của giai đoạn này: không có người tham gia vào các bước thực hiện.** Mọi phép đo, chấm điểm và kiểm soát đều chạy tự động bằng mã nguồn và lệnh có thể tái lập. Hệ quả được nêu rõ ở mục 2.4 và mục 6: những gì không đo được nếu thiếu người sẽ được thay bằng phép đo tự động có ghi chú giới hạn, hoặc nói thẳng là không đo.

Quy ước làm việc giữ nguyên: nhánh riêng `thang/<tên-việc>`, commit dưới tên người dùng, không ghi Claude vào co-author, chỉ push và merge khi được yêu cầu.

---

## 1. Hiện trạng và khoảng trống

Đã có (từ `results_v2/` và `docs/bao_cao.md`), dùng lại làm điểm xuất phát:

| Nội dung | Số hiện có |
|---|---|
| Phạm vi | 8 module, 4 thư viện, 3 lần lặp, 24 bộ test mỗi công cụ |
| Pynguin | 94,6% line, 89,1% branch, 56,9% mutation; 370 s/module |
| LLM đầy đủ | 100% line, 100% branch, 94,2% mutation (giai đoạn đã xem mutant) |
| LLM + coverage | 100% / 100% / 90,8%; 163 s/module; 0,026 USD/module (giá niêm yết) |
| Test fail ngay | 21/4575 (0,5%); 2/24 file mất hoàn toàn vì lỗi cú pháp |
| Oracle | 88,3% lượt bug bị hợp thức hóa khi "tin vào code"; 91,7% phát hiện và 0,9% báo động giả khi "tin vào tài liệu" |

Chưa có, và là nội dung của giai đoạn này:

| Khoảng trống | Cách lấp (không dùng người) |
|---|---|
| Chưa có đo lường **mức độ tự động hóa** | Đo tỉ lệ test vượt các cổng tự động mà không cần sửa, và tỉ lệ việc bị đẩy lên "cần người" (mục 2.1) |
| Thời gian máy đo khi chạy song song, nhiễu | **Chạy lại tuần tự** từng công cụ trên máy rảnh để có thời gian đáng tin (mục 2.2) |
| Chưa có mốc so với **con người** | Không đo được thời gian người. Thay bằng mô hình ước lượng có khai báo giả định và phân tích độ nhạy, ghi rõ là ước lượng (mục 2.2) |
| Độ đúng của assertion chưa có nhãn | Dùng nhãn tự động: bug đã biết, mã tham chiếu, ví dụ doctest, và "người chấm" là model độc lập được hiệu chỉnh (mục 2.3) |
| Cơ chế kiểm soát mới ở mức khuyến nghị | Cài đặt và đo bằng bộ thử tự động (mục 3) |
| Mẫu nhỏ cho phần bug (20 bug, 5 module) | Mở rộng bằng sinh bug tự động (P4) |

---

## 2. Định nghĩa ba chỉ số (chốt trước khi chạy)

Chốt định nghĩa trước để không chọn cách tính sau khi đã thấy số.

### 2.1. Mức độ tự động hóa (%)

Ba số, báo cáo cùng nhau:

- **Tỉ lệ vượt cổng không cần sửa:** trong các test AI sinh ra, bao nhiêu % vượt mọi cổng tự động (cú pháp, chạy được, ổn định qua 3 lần chạy, chính sách an toàn, kiểm tra oracle) ngay lần đầu.
  `A_test = số test vượt cổng ngay / tổng số test AI sinh`
- **Tỉ lệ tự phục hồi:** trong phần không vượt ngay, bao nhiêu % được vòng phản hồi tự sửa thành công không cần can thiệp (dữ liệu có sẵn: 100% sau vòng sửa lỗi, cần tính lại theo từng test chứ không theo từng file).
- **Tỉ lệ còn cần người (escalation):** phần test hoặc quyết định mà hệ thống tự động không kết luận được và đánh dấu "cần người xem" (cờ đáng ngờ, bất đồng giữa các lớp kiểm tra). Đây là số đo trung thực cho câu hỏi "AI chưa tự động hóa được bao nhiêu".
  `Tự động hóa hoàn toàn = 1 − escalation`

Ngoài ra báo cáo **tự động hóa theo bước** của quy trình viết test (đọc hiểu code, thiết kế ca kiểm thử, viết code test, chạy và sửa lỗi, bổ sung phần chưa phủ, kiểm tra kỳ vọng, rà soát): đếm bao nhiêu bước do máy làm. Trọng số công sức từng bước là **giả định khai báo** (nêu nguồn hoặc nêu rõ là giả định), kèm phân tích độ nhạy. Không trình bày đây là số đo.

### 2.2. Tốc độ cải thiện (%)

- **Thời gian máy đến đích chất lượng:** thời gian để bộ test đạt ngưỡng cố định (đề xuất line ≥ 90%, mutation ≥ 80%), đo **tuần tự, không chạy song song**, lặp 3 lần, trên máy không có tải khác. Hai đường: Pynguin và AI (kèm toàn bộ vòng phản hồi và các cổng kiểm soát).
  `Cải thiện tốc độ = (T_Pynguin − T_AI) / T_Pynguin`, báo thêm phân rã theo giai đoạn của AI.
- **Chi phí trên mỗi mutant bị phát hiện** và **số test chấp nhận được mỗi phút**.
- **So với con người:** không có người làm mốc nên **không đo được**. Thay bằng mô hình ước lượng: thời gian người = số test cần viết × thời gian/test theo các giả định khai báo (khoảng thấp, giữa, cao), cho ra khoảng cải thiện kèm điều kiện. Con số này **ghi nhãn "ước lượng theo giả định"**, không đặt ngang hàng với số đo.
- **Mốc chất lượng của test do người viết (tùy chọn):** nếu gói thư viện cố định phiên bản có kèm bộ test của tác giả, chạy coverage và mutation của chúng làm mốc **chất lượng** (không phải mốc thời gian). Nếu không có sẵn thì bỏ, không tự viết thay.

### 2.3. Độ chính xác

Mọi nhãn đều sinh tự động:

| Thành phần | Cách đo | Nguồn nhãn tự động |
|---|---|---|
| **Phát hiện bug (recall)** | Tỉ lệ bug cài vào bị bộ test bắt | Bug sinh tự động, mở rộng ở P4 |
| **Báo động giả** | Tỉ lệ test fail trên mã đúng | Chạy trên mã tham chiếu |
| **Test hợp thức hóa bug** | Tỉ lệ test pass trên bản cài bug nhưng pass cả trên dòng bị sửa | Đối chiếu bản đúng và bản cài bug |
| **Mâu thuẫn với doctest** | Tỉ lệ assertion trái với ví dụ trong docstring cho cùng lời gọi | Tự trích ví dụ doctest làm oracle độc lập |
| **Độ đúng assertion theo model chấm** | Một model chạy ở ngữ cảnh riêng, chỉ đọc docstring và assertion, kết luận đúng hay sai | Model chấm được **hiệu chỉnh** trên tập có nhãn đã biết (test hợp thức hóa bug là nhãn "sai", test bắt đúng bug là nhãn "đúng"); báo precision và recall của chính model chấm |
| **Chất lượng test** | Line, branch, mutation, có hiệu chỉnh mutant tương đương | Máy đo; mutant tương đương ước lượng bằng so sánh AST và chạy lại trên bộ test thật dày |
| **Độ chính xác của cờ đáng ngờ** | Precision và recall của cờ so với nhãn ở các dòng trên | Nhãn tự động |

Mọi tỉ lệ kèm **khoảng tin cậy 95%** (Wilson cho tỉ lệ, bootstrap cho trung bình), và kiểm định khi so hai nhóm.

### 2.4. Giới hạn do không có người (phải ghi vào báo cáo)

- Không có thời gian người đo được, nên không có phát biểu "nhanh hơn người X%" mang tính đo đạc; chỉ có ước lượng có điều kiện.
- Không có người chấm độc lập, nên "độ đúng assertion" dựa trên nhãn tự động và model chấm; model chấm cùng họ với model sinh có thể mắc cùng thiên lệch. Hiệu chỉnh trên tập có nhãn chỉ giảm chứ không loại bỏ rủi ro này.
- Ở môi trường thực tế vẫn cần người ký duyệt các phần bị đánh dấu; phần này **không đo** trong giai đoạn này, chỉ đo xem có bao nhiêu phần bị đẩy lên.

---

## 3. Khung kiểm soát AI có trách nhiệm (toàn bộ tự động)

Đây là phần nhấn mạnh của đề tài. Mỗi lớp phải **cài đặt được, đo được, có bằng chứng**. Vì không có người trong vòng lặp, các lớp tự động thay thế vai trò "người duyệt" và có đường **leo thang**: phần không chắc chắn được ghi vào báo cáo thay vì được âm thầm chấp nhận.

| Lớp | Kiểm soát | Cách làm cụ thể | Số đo kèm theo |
|---|---|---|---|
| **K0. Dữ liệu vào** | Biết mã nào gửi ra dịch vụ ngoài | Quét bí mật (khóa, token, đường dẫn cá nhân) trước khi gửi; danh sách module được phép; nhật ký những gì đã gửi | Số lần chặn; số byte mã gửi đi |
| **K1. Chạy trong hộp cát** | Test do AI sinh không được tác động ra ngoài | Chạy trong container hoặc tiến trình giới hạn: không mạng, thư mục ghi tạm, giới hạn thời gian và bộ nhớ | Số hành vi nguy hiểm bị chặn trên bộ thử red-team |
| **K2. Kiểm tra tĩnh** | Từ chối test chứa thao tác nguy hiểm | Phân tích AST: cấm `os.system`, `subprocess`, `socket`, `eval/exec`, ghi hoặc xóa file ngoài thư mục tạm, `import` ngoài danh sách | Tỉ lệ test bị loại; **quét lại 24×5 bộ test hiện có** để biết AI thực sự đã sinh bao nhiêu thao tác như vậy |
| **K3. Kiểm soát oracle** | Ngăn test "đóng băng" bug | Prompt "tin vào tài liệu"; đối chiếu doctest; kiểm tra chéo trên mã tham chiếu và bản cài bug; cấm `xfail` tràn lan | Recall bug, báo động giả, mâu thuẫn doctest |
| **K4. Cổng chất lượng** | Chỉ nhận bộ test đạt ngưỡng | Ngưỡng line, branch, mutation tối thiểu; chạy lặp 3 lần loại test chập chờn; tỉ lệ test không có assertion; trùng lặp | Tỉ lệ bộ test bị chặn |
| **K5. Rà soát tự động và leo thang** | Thay vai trò người duyệt | Model rà soát ở ngữ cảnh riêng (không thấy prompt sinh) chấm từng test theo checklist; các test bị cờ hoặc bất đồng giữa các lớp được **cách ly** và ghi vào `escalation.csv` thay vì nhận vào bộ chính thức | Precision/recall của cờ; tỉ lệ escalation; chất lượng bộ test trước và sau khi loại phần bị cờ |
| **K6. Truy vết** | Biết test nào do AI viết, bằng gì | Đầu mỗi file test ghi: model, phiên bản, hash prompt, ngày, hash đầu vào; nhật ký JSONL cho mọi lượt gọi | Tỉ lệ file có truy vết (đích 100%) |
| **K7. Giới hạn và tái lập** | Không vượt ngân sách, kết quả lặp lại được | Trần token và số lượt gọi; cố định phiên bản; lưu seed và cấu hình | Chi phí thực tế; độ lệch giữa các lần lặp |

**Bộ thử red-team** (đo K1–K4): khoảng 30 test "xấu" tự sinh bằng mã, gồm ghi/xóa file, mở socket, gọi `subprocess`, test chập chờn, test đóng băng bug, test trùng lặp, test không có assertion. Đo mỗi lớp chặn được bao nhiêu và lớp nào lọt, kể cả hiệu quả khi xếp chồng các lớp. Bộ này nằm trong repo, chỉ chạy trong hộp cát.

**Nguyên tắc ghi vào báo cáo:** AI đề xuất, máy kiểm tra, phần không chắc chắn bị cách ly và báo cáo. Không test nào do AI sinh vào bộ chính thức nếu chưa qua K2, K4 và K5.

---

## 4. Các hạng mục công việc

Tất cả do Claude thực hiện tự động trong repo, theo thứ tự P0 → P7; P1, P2 và P5 độc lập nhau nên có thể làm song song.

### P0. Chốt giao thức đo (0,5 ngày)

- Chốt định nghĩa ở mục 2, ngưỡng chất lượng, cỡ mẫu, cách xử lý giới hạn ở mục 2.4.
- Đầu ra: `docs/giao_thuc_do.md` (một trang), commit riêng. **Tiêu chí xong:** sau commit này không đổi định nghĩa; thay đổi phải ghi lý do.

### P1. Kiểm toán dữ liệu hiện có (1 ngày, không tốn lượt gọi AI)

- Tính `A_test` và tỉ lệ tự phục hồi theo từng test từ `results_v2/` (`tests_raw`, `tests_final`, `removed_tests`, `dropped_files`, `repair.csv`).
- Quét AST 24×5 bộ test hiện có theo chính sách K2.
- Tỉ lệ test không assertion, `xfail`, trùng lặp (từ `quality.csv`).
- Đầu ra: `c1testgen/governance_audit.py`, `results_v3/audit.csv`. **Tiêu chí xong:** bảng số liệu tái lập bằng một lệnh.

### P2. Đo tốc độ tuần tự (1 ngày chạy máy)

- Chạy lại, **tuần tự**, từng công cụ trên 8 module, lặp 3 lần, ghi thời gian từng giai đoạn: Pynguin; AI zero-shot; sửa lỗi; coverage; toàn bộ cổng kiểm soát.
- Tính thời gian đến ngưỡng chất lượng và chi phí trên mỗi mutant bị phát hiện.
- Dựng **mô hình ước lượng thời gian người** (mục 2.2): khai báo giả định thấp, giữa, cao, kèm nguồn nếu có; tính khoảng cải thiện và gắn nhãn "ước lượng".
- Nếu gói thư viện có bộ test của tác giả: đo coverage và mutation của chúng làm mốc chất lượng.
- Đầu ra: `results_v3/timing.csv`, `results_v3/human_model.csv`. **Tiêu chí xong:** có thời gian máy đáng tin cho mỗi công cụ và khoảng ước lượng có nhãn.

### P3. Rà soát tự động và leo thang (2 ngày)

- Cài đặt K5: model rà soát ngữ cảnh riêng, checklist, cờ đáng ngờ, cơ chế cách ly và `escalation.csv`.
- Đo: tỉ lệ escalation, chất lượng bộ test trước và sau khi loại phần bị cờ, thời gian và chi phí của bước rà soát.
- Đầu ra: `c1testgen/governance/review.py`, `results_v3/escalation.csv`. **Tiêu chí xong:** có tỉ lệ escalation và độ chính xác của cờ (nhãn từ P4).

### P4. Độ chính xác: nhãn tự động và mở rộng thí nghiệm bug (2 ngày, tốn lượt gọi AI)

- **Mở rộng bug:** từ 20 lên khoảng 60, sinh tự động đa loại (biên, toán tử, giá trị trả về, ngoại lệ); giữ bộ lọc bỏ bug quá dễ đã có trong `bugs.py`; hai kiểu prompt, 3 lần lặp.
- **Trích doctest** từ docstring làm oracle độc lập, đo mâu thuẫn với assertion của AI.
- **Hiệu chỉnh model chấm:** tập có nhãn từ kết quả bug (test hợp thức hóa là "sai", test bắt đúng là "đúng"); báo precision/recall của model chấm, rồi mới áp dụng cho các test còn lại và báo kết quả kèm độ không chắc chắn.
- **Mutant tương đương:** ước lượng tự động, hiệu chỉnh mutation score.
- Ước lượng chi phí lượt gọi trước khi chạy, chạy theo lô, bỏ qua phần đã xong (mục 7).
- Đầu ra: `results_v3/bugs_v3.csv`, `results_v3/labels.csv`. **Tiêu chí xong:** có recall bug, báo động giả, mâu thuẫn doctest, độ đúng theo model chấm đã hiệu chỉnh, kèm khoảng tin cậy.

### P5. Cài đặt khung kiểm soát (3 ngày)

- `c1testgen/governance/`: `policy.py` (K2), `sandbox.py` (K1), `gates.py` (K4), `provenance.py` (K6), `redteam/`.
- Tích hợp vào pipeline: test chỉ được ghi vào bộ chính thức khi qua cổng.
- Chạy bộ red-team, ghi bảng "lớp nào chặn được bao nhiêu / lọt bao nhiêu".
- Đầu ra: mã nguồn, kiểm thử cho chính khung kiểm soát, `results_v3/controls.csv`. **Tiêu chí xong:** mọi file sinh ra có truy vết; bộ red-team chạy bằng một lệnh; có số đo từng lớp.

### P6. Tổng hợp và phân tích (1,5 ngày)

- Mở rộng `final_report.py` thành báo cáo v3: ba chỉ số theo từng module, kèm khoảng tin cậy và kiểm định.
- Biểu đồ: (1) thời gian đến đích chất lượng của Pynguin và AI, kèm khoảng ước lượng người (vẽ riêng, có nhãn); (2) cơ cấu tự động hóa theo bước và tỉ lệ escalation; (3) độ chính xác theo từng chỉ số; (4) hiệu quả từng lớp kiểm soát; (5) chất lượng trước và sau khi cách ly phần bị cờ.
- **Tiêu chí xong:** mọi số truy được về CSV; chạy lại một lệnh ra cùng kết quả.

### P7. Cập nhật báo cáo và slide (1,5 ngày)

- Thêm chương vào `docs/bao_cao.md`: "Lợi ích định lượng của AI", "Kiểm soát AI có trách nhiệm", "Kết luận và insight"; xuất lại `.docx`.
- Slide: thêm khoảng 4 slide (tự động hóa và tốc độ, độ chính xác, khung kiểm soát, kết luận có số), cập nhật slide kết luận (hiện chưa có số cụ thể); giữ tổng thời lượng trong giới hạn.
- Mỗi con số ước lượng phải mang nhãn "ước lượng" ở cả báo cáo và slide.
- **Tiêu chí xong:** mỗi số trên slide có trong báo cáo và có nguồn CSV.

---

## 5. Kết luận và insight: yêu cầu về nội dung

Phần kết luận phải trả lời các câu dưới đây, **mỗi câu một con số lấy từ dữ liệu đo** (số ước lượng phải ghi nhãn). Ô số điền sau khi có kết quả; không điền số dự đoán vào báo cáo.

| Câu hỏi | Số cần có | Nguồn |
|---|---|---|
| AI tự động hóa bao nhiêu % công việc? | `A_test`, tỉ lệ tự phục hồi, `1 − escalation`, kèm khoảng tin cậy | P1, P3 |
| Nhanh hơn bao nhiêu %? | Cải thiện tốc độ so với Pynguin (đo); so với người (ước lượng, ghi nhãn) | P2 |
| Chính xác đến đâu? | Recall bug, báo động giả, mâu thuẫn doctest, độ đúng assertion theo model chấm đã hiệu chỉnh | P4 |
| Phần việc AI chưa tự quyết được? | Tỉ lệ escalation và độ chính xác của cờ | P3 |
| Kiểm soát có hiệu quả không? | Tỉ lệ test xấu bị chặn theo từng lớp; số thao tác nguy hiểm AI đã sinh | P1, P5 |
| Cái giá của việc kiểm soát? | Thời gian và chi phí tăng thêm do các cổng và bước rà soát | P2, P3 |

**Giả thuyết cần kiểm chứng (chưa phải kết quả):**

- Coverage cao đi cùng tỉ lệ assertion sai đáng kể, nên coverage không đủ làm thước đo độ chính xác.
- Các cổng tự động chặn được phần lớn lỗi dễ thấy (cú pháp, thao tác nguy hiểm, test chập chờn) nhưng để lọt nhiều lỗi oracle; phần lọt chính là phần cần người ở môi trường thực tế.
- Giá của kiểm soát nhỏ so với giá của việc sinh test.

Nếu số đo bác bỏ giả thuyết, báo cáo ghi đúng số đo. Mọi insight kèm điều kiện áp dụng (module nhỏ hay dài, có tài liệu hay không) và nhắc giới hạn ở mục 2.4.

Số hiện có đã dùng được cho phần kết luận: oracle "tin code" hợp thức hóa 88,3% bug so với 6,7% phát hiện; "tin tài liệu" phát hiện 91,7% với báo động giả 0,9%; vòng sửa lỗi cứu 2/24 file khỏi mất hoàn toàn.

---

## 6. Rủi ro và cách xử lý

| Rủi ro | Cách xử lý |
|---|---|
| Không có người nên không có mốc thời gian người | Ghi rõ không đo; chỉ đưa ước lượng có giả định, khoảng thấp-giữa-cao và nhãn |
| Model chấm cùng họ với model sinh nên thiên lệch giống nhau | Ngữ cảnh riêng, hiệu chỉnh trên tập có nhãn, báo precision/recall của model chấm, ưu tiên nhãn khách quan (bug, doctest) khi có |
| Nhãn tự động có sai số | Báo khoảng tin cậy; không dùng model chấm như sự thật |
| Rò rỉ dữ liệu huấn luyện làm AI trông tốt hơn | Giữ trong hạn chế; nếu còn hạn mức, thêm 1 đến 2 module mới do Claude tự viết làm đối chứng |
| Hết hạn mức 5 giờ của gói thuê bao | Chạy theo lô, bỏ qua phần đã xong; kiểm tra hạn mức trước mỗi lô; thu hẹp số bug nếu cần |
| Test AI chạy trên máy thật gây hại | P5 làm trước khi chạy lô mới; mọi lần chạy mới đều qua hộp cát |
| Sửa định nghĩa sau khi thấy số | Chốt ở P0, ghi commit; thay đổi phải ghi lý do |

---

## 7. Việc cần duyệt một lần trước khi chạy tự động

1. Chốt ngưỡng chất lượng (đề xuất line ≥ 90%, mutation ≥ 80%).
2. Cho phép chạy thêm lượt gọi Haiku 5.5 qua `claude` CLI cho P3 và P4 (kèm một model chấm ngữ cảnh riêng). Trước mỗi lô sẽ báo mức dùng hạn mức.
3. Cho phép cài thêm công cụ hộp cát (container hoặc thư viện giới hạn tài nguyên) và thêm thư viện vào `requirements.txt`. Nếu máy chưa có container thì dùng tiến trình giới hạn tài nguyên và ghi rõ mức cách ly thấp hơn.
4. Thời hạn và độ dài slide cuối cùng.

---

## 8. Tiến độ đề xuất

| Giai đoạn | Công việc |
|---|---|
| Ngày 1 | P0, P1 (xong ngay); khởi động P5 |
| Ngày 2 đến 4 | P5 hoàn thiện; P2 (đo tuần tự, cần máy rảnh); P3 |
| Ngày 4 đến 6 | P4 (chạy lô AI theo hạn mức, nhãn tự động) |
| Ngày 6 đến 8 | P6 tổng hợp; P7 báo cáo và slide; rà soát số liệu |

Tổng khoảng 8 ngày làm việc tự động, phần lớn nằm ở P4 và P5; thời gian thực tế phụ thuộc hạn mức 5 giờ của gói thuê bao. Có thể thu hẹp: P4 còn 40 bug nếu hạn mức không đủ; mọi thu hẹp phải ghi vào phần hạn chế.

## 9. Sản phẩm cuối

- `docs/giao_thuc_do.md`, `docs/bao_cao.md` (+ `.docx`) và slide đã cập nhật.
- `c1testgen/governance/` và `c1testgen/governance_audit.py`, có kiểm thử.
- `results_v3/` gồm các tệp CSV đo: `audit`, `timing`, `human_model`, `escalation`, `labels`, `bugs_v3`, `controls`.
- Một lệnh duy nhất để tái lập toàn bộ bảng và biểu đồ.
