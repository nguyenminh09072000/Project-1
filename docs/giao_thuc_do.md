# Giao thức đo (chốt trước khi chạy)

Chốt ngày 2026-12-06, trước khi chạy bất kỳ phép đo nào của giai đoạn 2. Thay đổi sau thời điểm này phải ghi lý do trong báo cáo. Chi tiết nằm trong [`ke_hoach_tiep_theo.md`](ke_hoach_tiep_theo.md); tài liệu này chỉ chốt các tham số.

## Tham số

| Mục | Giá trị chốt |
|---|---|
| Ngưỡng chất lượng "đạt đích" | line coverage ≥ 90% và mutation score ≥ 80% |
| Số lần lặp | 3 (rep0, rep1, rep2) như giai đoạn 1 |
| Khoảng tin cậy | 95%; Wilson cho tỉ lệ, bootstrap 10 000 lần cho trung bình |
| Đo thời gian | tuần tự, một tiến trình sinh/đánh giá tại một thời điểm; ghi số lõi CPU và tải nền |
| Mô hình LLM | claude-haiku-5-5, effort medium, qua `claude` CLI |
| Ngân sách hạn mức | dừng khi hạn mức 5 giờ ≥ 70%, chờ reset rồi chạy tiếp; không dùng extra usage |
| Hộp cát | tiến trình giới hạn (thư mục tạm riêng, chặn mạng bằng mã, giới hạn thời gian/bộ nhớ); mức cách ly thấp hơn container, ghi rõ trong báo cáo |
| Không có người tham gia | mọi nhãn, chấm điểm, rà soát đều tự động |

## Định nghĩa chỉ số

- `A_test = số test vượt mọi cổng tự động ngay lần đầu / tổng số test AI sinh` (theo test, không theo file).
- `Tự phục hồi = số test không vượt ngay nhưng được vòng phản hồi sửa xong / số test không vượt ngay`.
- `Escalation = số test bị cách ly (cờ đáng ngờ, các lớp bất đồng) / tổng số test`; `Tự động hóa hoàn toàn = 1 − Escalation`.
- `Cải thiện tốc độ = (T_Pynguin − T_AI) / T_Pynguin`, T là thời gian máy đến ngưỡng đạt đích, gồm cả vòng phản hồi và các cổng kiểm soát.
- Thời gian so với người: chỉ là **ước lượng theo giả định** (khoảng thấp, giữa, cao), luôn mang nhãn "ước lượng".
- Độ chính xác: recall bug; báo động giả; tỉ lệ hợp thức hóa bug; mâu thuẫn với doctest; độ đúng assertion theo model chấm (kèm precision/recall của model chấm trên tập có nhãn).

## Giới hạn chấp nhận từ đầu

Không có thời gian người đo được; nhãn tự động có thể sai; model chấm cùng họ với model sinh. Xem mục 2.4 của kế hoạch.
