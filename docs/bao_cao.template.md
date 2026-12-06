# Ứng dụng AI trong phát triển phần mềm: khảo sát tác vụ sinh unit test

Báo cáo trình bày theo bốn câu hỏi: công cụ truyền thống làm được gì, nó gặp khó khăn gì, AI giải quyết các khó khăn đó thế nào, và dùng AI thì phát sinh lỗi, khó khăn gì.

## 0. Tóm tắt

- **Baseline truyền thống (Pynguin)** đạt trung bình 94,6% line, 89,1% branch nhưng chỉ 56,9% mutation score; test khó đọc.
- **LLM (Claude Haiku 5.5)** sau vòng sửa lỗi và coverage đạt 100% line, 100% branch, 90,8% mutation score trên cùng 8 module.
- **Vấn đề lớn nhất của AI không phải là test chạy không được** (chỉ 0,5% số test fail ngay) mà là **oracle**: khi code có bug và prompt coi code là đúng, 88,3% số lượt bug bị test "hợp thức hoá".
- Đổi một đoạn prompt sang "tin vào tài liệu" nâng tỉ lệ phát hiện bug từ 6,7% lên 91,7% trong thí nghiệm này.

## 1. Thiết lập thí nghiệm

### 1.1. Đối tượng kiểm thử

8 module thuộc 4 thư viện Python mã nguồn mở, phiên bản cố định. Không dùng test có sẵn của thư viện.

{{table:dataset}}

### 1.2. Công cụ và cấu hình

- **Pynguin 0.48** (thuật toán DynaMOSA), ngân sách tìm kiếm 300 s/module, 3 seed.
- **Claude Haiku 5.5**, effort medium, gọi qua `claude` CLI (đã tắt toàn bộ công cụ, thay system prompt), 3 lần lặp.
- Bốn giai đoạn LLM, mỗi giai đoạn lưu một ảnh chụp bộ test: **zero-shot** → **+ sửa lỗi** (đưa traceback lại, tối đa 3 vòng, xoá test vẫn fail) → **+ coverage** (đưa dòng/nhánh chưa phủ) → **đầy đủ** (đưa thêm mutant còn sống).

### 1.3. Chỉ số

- **Line / branch coverage**: đo bằng coverage.py, chỉ trên module đang kiểm thử.
- **Mutation score**: tỉ lệ mutant (toán tử của mutmut 2.x) bị bộ test phát hiện.
- Mọi bộ test đi qua cùng một bước làm sạch (bỏ file không import được, bỏ test fail hoặc flaky) trước khi đo.

Số bộ test đã đánh giá:

{{table:runs}}

## 2. Baseline: sinh unit test truyền thống

Pynguin sinh test bằng tìm kiếm tiến hoá: tạo chuỗi lời gọi ngẫu nhiên, lai ghép và đột biến chúng để phủ thêm nhánh, rồi lấy **giá trị chạy ra thực tế** làm assert.

{{table:pynguin_time}}

{{fig:pynguin_time|Thời gian sinh test của Pynguin theo module (trung bình 3 seed)}}

Điểm mạnh: không tốn phí API, chạy hoàn toàn trên máy, coverage cao ở các module đơn giản, và 99,2% test sinh ra pass ngay.

## 3. Khó khăn của cách truyền thống

### 3.1. Coverage cao nhưng phát hiện lỗi yếu

Trung bình 94,6% line coverage nhưng chỉ 56,9% mutation score: nhiều dòng được **chạy qua** mà không được **kiểm tra**.

{{fig:module_line_coverage|Line coverage theo module}}

{{fig:module_branch_coverage|Branch coverage theo module}}

{{fig:module_mutation_score|Mutation score theo module}}

### 3.2. Test khó đọc, khó bảo trì

{{table:quality}}

{{fig:quality|Dấu hiệu test khó đọc hoặc yếu}}

Ví dụ một test Pynguin sinh cho `flutils.strutils` (toàn bộ tên hàm, tên biến đều vô nghĩa):

```python
def test_1():
    var_0 = "\\uK]!p^"
    var_1 = strutils_.underscore_to_camel(text="s")
    assert var_1 == "s"
    var_2 = strutils_.as_escaped_utf8_literal(text=var_1)
    assert var_2 == "\\x73"
```

Gần một phần tư số test được đánh dấu `xfail` (cách Pynguin ghi nhận ngoại lệ), và một tỉ lệ tương tự không có assert nào.

### 3.3. Tốn thời gian và không ổn định

- Thời gian thực vượt ngân sách tìm kiếm tới hơn 2 lần ở một số module, do bước sinh assertion bằng phân tích đột biến.
- Kết quả phụ thuộc seed: độ lệch chuẩn mutation score giữa 3 lần chạy là 7,3 điểm.
- Theo ghi chú cấu hình của project (`config.yaml`), `boltons.strutils` từng cần giới hạn thời gian sinh assertion (ước tính khoảng 2,8 giờ nếu không giới hạn), và phải tắt subprocess mode vì trên Windows tìm kiếm gần như đứng yên (coverage 3%).

## 4. AI giải quyết các khó khăn đó như thế nào

### 4.1. Kết quả tổng hợp

{{table:overall}}

{{fig:overall|Chất lượng trung bình theo công cụ và giai đoạn}}

### 4.2. Đối chiếu từng khó khăn

- **Phát hiện lỗi yếu:** LLM đọc được ý nghĩa hàm nên chọn đầu vào ở biên và assert giá trị cụ thể. Ngay zero-shot đã đạt 89,6% mutation score ở 22/24 lượt chạy được (82,2% nếu tính cả 2 lượt hỏng).
- **Test khó đọc:** LLM không sinh tên `test_0`, không dùng `xfail`, mọi test đều có kiểm tra.
- **Thời gian:** giai đoạn "+ coverage" mất trung bình 163 s/module so với 370 s của Pynguin (cả hai đo trên cùng máy, có tải song song).
- **Ổn định:** sau vòng sửa lỗi, độ lệch chuẩn mutation score còn khoảng 1 điểm.

### 4.3. Mỗi vòng phản hồi đóng góp gì

- **Sửa lỗi** nhìn qua là bước đáng giá nhất (mutation score từ 82,2% lên 90,3%), nhưng **gần như toàn bộ mức tăng đến từ việc cứu 2 file bị lỗi cú pháp** (mục 5.2). Bỏ 2 lượt đó ra và so trên 22 lượt còn lại:

| Giai đoạn (22 lượt) | Line | Branch | Mutation |
|---|---:|---:|---:|
| zero-shot | 99,6% | 98,6% | 89,6% |
| + sửa lỗi | 99,7% | 98,8% | 89,8% |
| + coverage | 100,0% | 100,0% | 90,4% |
| đầy đủ | 100,0% | 100,0% | 93,8% |

  Vậy giá trị chính của vòng sửa lỗi ở đây là **chống thất bại toàn phần**, không phải tăng chất lượng trung bình.
- **Coverage** thêm phần còn thiếu, đưa line và branch lên 100%.
- **Mutation** nâng mutation score lên 94,2%. **Con số này không nên dùng để so với Pynguin**, vì model được cho xem đúng các mutant dùng để chấm. So sánh công bằng là giai đoạn "+ coverage": **90,8% so với 56,9%**.

{{table:stability}}

### 4.4. Kiểm định thống kê

Ghép cặp theo module (đã lấy trung bình 3 lần lặp), Wilcoxon signed-rank hai phía. Â12 > 0,5 nghĩa là biến thể LLM tốt hơn.

{{table:stats}}

Từ giai đoạn "+ sửa lỗi" trở đi, cả ba chỉ số đều cao hơn Pynguin với p < 0,05. Mẫu chỉ có 8 module và chưa hiệu chỉnh cho so sánh nhiều lần, nên p-value chỉ mang tính tham khảo.

### 4.5. Chi phí

{{table:cost}}

Thí nghiệm chạy bằng gói thuê bao nên không phát sinh tiền; cột giá là quy đổi theo đơn giá khai báo trong `config_v2.yaml`.

## 5. Lỗi và khó khăn khi dùng AI

### 5.1. Phân loại lỗi trong test thô

Chạy bộ test thô (trước khi sửa hay làm sạch), mỗi file hai lần để tách lỗi flaky.

{{table:error_totals}}

{{table:error_categories}}

{{fig:error_categories|Loại lỗi trong bộ test thô}}

{{fig:error_modules|Lỗi của LLM zero-shot theo module}}

Lưu ý khi đọc bảng: một lỗi cú pháp được đếm là 1 lỗi nhưng làm **mất cả file** (khoảng hơn một nghìn dòng test).

### 5.2. Hai lỗi cú pháp làm mất toàn bộ file

Xảy ra ở `toolz.itertoolz` (module dài, hai lượt hỏng sinh khoảng 51 và 55 nghìn token đầu ra) trong 2/3 lần lặp, dù model dừng bình thường chứ không bị cắt:

```text
Lần 1, dòng 132:   def test_accumulate_passes_(accumulated, element)_order():
Lần 3, dòng 1631:  </br>
```

Đây là lý do `toolz.itertoolz` zero-shot chỉ đạt trung bình 33,2% line coverage, và cho thấy **không thể dùng thẳng đầu ra của LLM mà không chạy kiểm tra**.

### 5.3. Trong vòng phản hồi

{{table:repair}}

{{table:loop_categories}}

Trong các lần chạy này, mọi lỗi đều hết sau **một** vòng sửa.

### 5.4. Vấn đề oracle: test "hợp thức hoá" bug

**Thiết kế.** Cài 20 bug một dòng (đổi điều kiện, toán tử) vào bản sao của 5 module, rồi cho từng công cụ sinh test từ code đã cài bug, không có vòng sửa. Với mỗi bug:

- **Phát hiện:** có test fail khi còn bug và pass khi sửa bug.
- **Hợp thức hoá:** không phát hiện, nhưng có test pass khi còn bug và fail khi sửa bug (test khoá chặt hành vi sai).
- **Không chạm tới:** không test nào phân biệt được.

Hai điều kiện cho LLM: **tin vào code** (prompt gốc: code hiện tại được coi là đúng) và **tin vào tài liệu** (báo code có thể có bug, kỳ vọng lấy theo docstring và tên hàm).

{{table:bugs}}

{{fig:bugs|Số phận của bug được cài}}

Pynguin phát hiện 0% là **do thiết kế**: assert của nó lấy từ chính kết quả chạy code, nên không có nguồn nào để biết code sai. Pynguin có thể gặp ngoại lệ do bug gây ra, nhưng nó ghi nhận ngoại lệ đó như hành vi mong đợi.

**Ví dụ thật.** `is_full_string` bị đổi `and` thành `or`. Prompt "tin vào code" sinh ra:

```python
def test_is_full_string_true_for_empty_string_due_to_short_circuit():
    # is_string('') is True, so the `or` short-circuits before the strip check.
    assert is_full_string('') is True
```

Prompt "tin vào tài liệu", cùng code đó:

```python
@pytest.mark.parametrize("value", ["", " ", "\t\n", None, 123])
def test_is_full_string_false_for_empty_blank_or_non_string(value):
    assert is_full_string(value) is False
```

Đáng chú ý: ở `string_utils.manipulation`, model **nhận ra** các điều kiện bị đảo và ghi ngay đầu file test rằng chúng "look inverted or otherwise defective", nhưng vẫn viết test khẳng định hành vi sai vì prompt yêu cầu như vậy. Nếu người dùng chỉ nhìn kết quả "tất cả test pass" thì cảnh báo này bị bỏ qua.

**Báo động giả.** Chạy lại các bộ test đó trên code **đúng**:

{{table:alarms}}

Prompt "tin vào code" fail nhiều trên code đúng chính vì đã khoá hành vi sai. Prompt "tin vào tài liệu" chỉ fail 0,9%.

**Code đã cài bug:**

{{table:seeded}}

### 5.5. Khó khăn khác gặp trong quá trình thực hiện

- **Truy cập model:** không có API key nên phải gọi qua CLI bằng gói thuê bao. CLI cũ chưa đăng nhập được, phải nâng cấp. Biến môi trường của ứng dụng chủ làm CLI báo sai API key.
- **Hạn mức:** gói thuê bao giới hạn theo cửa sổ 5 giờ, nên cần cơ chế bỏ qua module đã làm để chạy tiếp.
- **Quy mô bộ test:** LLM sinh trung bình khoảng 187–232 test/module, gấp 4–5 lần Pynguin. Coverage cao đi kèm chi phí đọc và duyệt lớn.
- **Chi phí đo mutation:** trên Windows, mutmut gốc quá chậm nên project dùng worker thường trực. Đã đối chứng bằng cách đưa code không đổi vào như một mutant (bảng dưới): mọi bộ test đều pass, tức worker không tạo ra "giết giả".

{{table:control}}

- **Thiết kế thí nghiệm cài bug:** bản chọn đầu tiên có nhiều mutant kiểu `x = None` làm hàm sập ngay, quá dễ phát hiện; phải lọc và chạy lại.
- **Rủi ro khi dùng thực tế:** mã nguồn phải gửi ra dịch vụ bên ngoài, và test do AI sinh được **thực thi trực tiếp** trên máy, không có sandbox trong thí nghiệm này.

## 6. Hạn chế của nghiên cứu

- **Rò rỉ dữ liệu:** 4 thư viện đều công khai và phổ biến, model có thể đã thấy khi huấn luyện. Điều này có thể làm cả coverage lẫn tỉ lệ phát hiện bug cao hơn thực tế.
- **Phạm vi hẹp:** 8 module, một ngôn ngữ, một model, một cách gọi (CLI). Không suy rộng sang model hay dự án khác.
- **Bug nhân tạo:** 20 bug một dòng, chỉ ở hàm public có docstring, được lọc bằng một bộ test tham chiếu; 5 bug được cài cùng lúc vào mỗi bản sao (ít hơn ở module không đủ ứng viên). Bug thật thường khó hơn, và code thật thường thiếu tài liệu để làm oracle.
- **Mutation score:** không loại mutant tương đương; phụ thuộc toán tử của mutmut.
- **Đo thời gian:** các tiến trình sinh và đánh giá chạy song song trên cùng một máy, nên thời gian chỉ để tham khảo và có thể ảnh hưởng nhẹ tới ngân sách tìm kiếm của Pynguin. Kết quả Pynguin vẫn gần với lần chạy trước đó của project trên máy khác (94,0 / 87,9 / 57,8 so với 94,6 / 89,1 / 56,9).
- **Chất lượng test** chỉ đo bằng chỉ số tĩnh, chưa có người đánh giá độc lập.

## 7. Kết luận và khuyến nghị

1. AI giải quyết tốt đúng những điểm yếu của công cụ tìm kiếm: sức phát hiện mutant, độ dễ đọc, độ ổn định.
2. Luôn **chạy và đưa lỗi trở lại** cho model: nó không làm test hay hơn nhiều, nhưng cứu được trường hợp mất cả file vì một lỗi nhỏ.
3. **Đừng coi "mọi test đều pass" là code đúng.** Nếu mục tiêu là tìm bug, hãy yêu cầu model suy kỳ vọng từ đặc tả; nếu mục tiêu là test hồi quy, phải biết rằng bug hiện có sẽ bị đóng băng.
4. Con người cần duyệt phần model đánh dấu là đáng ngờ, và duyệt test trước khi chạy trên môi trường quan trọng.

## Phụ lục: cách tái lập

```text
pip install -r requirements.txt
claude auth login
python -m c1testgen --config config_v2.yaml generate --tool pynguin
python -m c1testgen --config config_v2.yaml generate --tool llm
python -m c1testgen --config config_v2.yaml evaluate
python -m c1testgen.analyze config_v2.yaml
python -m c1testgen.bugs --tools llm pynguin --judge
python -m c1testgen.control config_v2.yaml
python -m c1testgen.final_report config_v2.yaml
```

Dữ liệu thô nằm trong `results_v2/`: `metrics.csv`, `errors_raw.csv`, `repair.csv`, `quality.csv`, `bugs.csv`, `bugs_false_alarms.csv`, `control.csv`; prompt, phản hồi và từng phiên bản file test ở `results_v2/tests/rep*/logs/`.
