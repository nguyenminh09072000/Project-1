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

| Module | Gói | Dòng | Câu lệnh | Nhánh | Mutant |
|---|---:|---:|---:|---:|---:|
| `string_utils.validation` | python-string-utils==1.0.0 | 657 | 152 | 64 | 173 |
| `string_utils.manipulation` | python-string-utils==1.0.0 | 649 | 201 | 64 | 233 |
| `flutils.strutils` | flutils==0.7 | 236 | 36 | 10 | 49 |
| `flutils.namedtupleutils` | flutils==0.7 | 186 | 72 | 30 | 54 |
| `toolz.itertoolz` | toolz==1.0.0 | 1058 | 363 | 180 | 225 |
| `toolz.dicttoolz` | toolz==1.0.0 | 339 | 105 | 42 | 60 |
| `boltons.mathutils` | boltons==25.0.0 | 249 | 113 | 50 | 113 |
| `boltons.strutils` | boltons==25.0.0 | 1289 | 382 | 160 | 741 |

### 1.2. Công cụ và cấu hình

- **Pynguin 0.48** (thuật toán DynaMOSA), ngân sách tìm kiếm 300 s/module, 3 seed.
- **Claude Haiku 5.5**, effort medium, gọi qua `claude` CLI (đã tắt toàn bộ công cụ, thay system prompt), 3 lần lặp.
- Bốn giai đoạn LLM, mỗi giai đoạn lưu một ảnh chụp bộ test: **zero-shot** → **+ sửa lỗi** (đưa traceback lại, tối đa 3 vòng, xoá test vẫn fail) → **+ coverage** (đưa dòng/nhánh chưa phủ) → **đầy đủ** (đưa thêm mutant còn sống).

### 1.3. Chỉ số

- **Line / branch coverage**: đo bằng coverage.py, chỉ trên module đang kiểm thử.
- **Mutation score**: tỉ lệ mutant (toán tử của mutmut 2.x) bị bộ test phát hiện.
- Mọi bộ test đi qua cùng một bước làm sạch (bỏ file không import được, bỏ test fail hoặc flaky) trước khi đo.

Số bộ test đã đánh giá:

| Công cụ | Số bộ test được đánh giá |
|---|---:|
| Pynguin | 24 |
| LLM zero-shot | 24 |
| LLM + sửa lỗi | 24 |
| LLM + coverage | 24 |
| LLM đầy đủ | 24 |

## 2. Baseline: sinh unit test truyền thống

Pynguin sinh test bằng tìm kiếm tiến hoá: tạo chuỗi lời gọi ngẫu nhiên, lai ghép và đột biến chúng để phủ thêm nhánh, rồi lấy **giá trị chạy ra thực tế** làm assert.

| Module | Thời gian sinh (s) | So với ngân sách 300s | Line | Mutation |
|---|---:|---:|---:|---:|
| `boltons.mathutils` | 385 | 1.3× | 97.9% | 67.8% |
| `boltons.strutils` | 615 | 2.0× | 88.7% | 38.6% |
| `flutils.namedtupleutils` | 305 | 1.0× | 98.6% | 53.7% |
| `flutils.strutils` | 6 | 0.0× | 100.0% | 72.1% |
| `string_utils.manipulation` | 151 | 0.5× | 99.0% | 80.8% |
| `string_utils.validation` | 650 | 2.2× | 91.2% | 45.1% |
| `toolz.dicttoolz` | 308 | 1.0× | 97.5% | 46.1% |
| `toolz.itertoolz` | 538 | 1.8× | 84.1% | 51.3% |

![Thời gian sinh test của Pynguin theo module (trung bình 3 seed)](figures/pynguin_time.png)

Điểm mạnh: không tốn phí API, chạy hoàn toàn trên máy, coverage cao ở các module đơn giản, và 99,2% test sinh ra pass ngay.

## 3. Khó khăn của cách truyền thống

### 3.1. Coverage cao nhưng phát hiện lỗi yếu

Trung bình 94,6% line coverage nhưng chỉ 56,9% mutation score: nhiều dòng được **chạy qua** mà không được **kiểm tra**.

![Line coverage theo module](figures/module_line_coverage.png)

![Branch coverage theo module](figures/module_branch_coverage.png)

![Mutation score theo module](figures/module_mutation_score.png)

### 3.2. Test khó đọc, khó bảo trì

| Chỉ số | Pynguin | LLM zero-shot | LLM đầy đủ |
|---|---:|---:|---:|
| Tên test dạng test_0, test_1 | 100.0% | 0.0% | 0.0% |
| Biến tên vô nghĩa (var_0, x...) | 100.0% | 19.9% | 18.2% |
| Test đánh dấu xfail | 23.4% | 0.0% | 0.0% |
| Test không có assert | 23.7% | 0.0% | 0.0% |
| Số kiểm tra / test | 1.5 | 1.3 | 1.3 |
| Số dòng / test | 6.3 | 2.8 | 3.1 |
| Chuỗi literal dài nhất (ký tự, TB) | 1547.7 | 58.0 | 204.3 |

![Dấu hiệu test khó đọc hoặc yếu](figures/quality.png)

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

| Công cụ | Line | Branch | Mutation | Test pass ngay | Số test | Thời gian (s) |
|---|---:|---:|---:|---:|---:|---:|
| Pynguin | 94.6% | 89.1% | 56.9% | 99.2% | 45.2 | 370 |
| LLM zero-shot | 91.3% | 90.4% | 82.2% | 91.4% | 186.9 | 133 |
| LLM + sửa lỗi | 99.7% | 98.7% | 90.3% | 100.0% | 216.5 | 150 |
| LLM + coverage | 100.0% | 100.0% | 90.8% | 100.0% | 221.1 | 163 |
| LLM đầy đủ | 100.0% | 100.0% | 94.2% | 100.0% | 232.0 | 261 |

![Chất lượng trung bình theo công cụ và giai đoạn](figures/overall.png)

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

| Công cụ | Độ lệch chuẩn Line coverage | Độ lệch chuẩn Branch coverage | Độ lệch chuẩn Mutation score |
|---|---:|---:|---:|
| Pynguin | 1.8% | 3.1% | 7.3% |
| LLM zero-shot | 7.4% | 7.8% | 8.3% |
| LLM + sửa lỗi | 0.2% | 0.7% | 1.4% |
| LLM + coverage | 0.0% | 0.0% | 1.1% |
| LLM đầy đủ | 0.0% | 0.0% | 0.5% |

### 4.4. Kiểm định thống kê

Ghép cặp theo module (đã lấy trung bình 3 lần lặp), Wilcoxon signed-rank hai phía. Â12 > 0,5 nghĩa là biến thể LLM tốt hơn.

| Biến thể | Chỉ số | Chênh lệch (điểm %) | Số module | p (Wilcoxon) | Â12 |
|---|---:|---:|---:|---:|---:|
| LLM zero-shot | Line coverage | -3.3 | 8 | 0.3750 | 0.75 |
| LLM zero-shot | Branch coverage | +1.3 | 8 | 0.4375 | 0.70 |
| LLM zero-shot | Mutation score | +25.2 | 8 | 0.0234 | 0.83 |
| LLM + sửa lỗi | Line coverage | +5.1 | 8 | 0.0312 | 0.89 |
| LLM + sửa lỗi | Branch coverage | +9.7 | 8 | 0.0312 | 0.80 |
| LLM + sửa lỗi | Mutation score | +33.3 | 8 | 0.0078 | 0.95 |
| LLM + coverage | Line coverage | +5.4 | 8 | 0.0156 | 0.94 |
| LLM + coverage | Branch coverage | +10.9 | 8 | 0.0312 | 0.88 |
| LLM + coverage | Mutation score | +33.9 | 8 | 0.0078 | 0.95 |
| LLM đầy đủ | Line coverage | +5.4 | 8 | 0.0156 | 0.94 |
| LLM đầy đủ | Branch coverage | +10.9 | 8 | 0.0312 | 0.88 |
| LLM đầy đủ | Mutation score | +37.3 | 8 | 0.0078 | 0.95 |

Từ giai đoạn "+ sửa lỗi" trở đi, cả ba chỉ số đều cao hơn Pynguin với p < 0,05. Mẫu chỉ có 8 module và chưa hiệu chỉnh cho so sánh nhiều lần, nên p-value chỉ mang tính tham khảo.

### 4.5. Chi phí

| Giai đoạn (luỹ kế) | Lượt gọi | Token đầu ra | Giá niêm yết ước tính (USD/module) |
|---|---:|---:|---:|
| LLM zero-shot | 1.0 | 34,570 | 0.0179 |
| LLM + sửa lỗi | 1.3 | 39,394 | 0.0223 |
| LLM + coverage | 2.0 | 41,298 | 0.0255 |
| LLM đầy đủ | 2.9 | 48,642 | 0.0309 |

Thí nghiệm chạy bằng gói thuê bao nên không phát sinh tiền; cột giá là quy đổi theo đơn giá khai báo trong `config_v2.yaml`.

## 5. Lỗi và khó khăn khi dùng AI

### 5.1. Phân loại lỗi trong test thô

Chạy bộ test thô (trước khi sửa hay làm sạch), mỗi file hai lần để tách lỗi flaky.

| Công cụ | Số test sinh ra | Pass ngay | Fail ngay | Tỉ lệ fail |
|---|---:|---:|---:|---:|
| LLM zero-shot | 4575 | 4554 | 21 | 0.5% |
| Pynguin | 1134 | 1117 | 17 | 1.5% |

| Loại lỗi | LLM zero-shot | Pynguin |
|---|---:|---:|
| Giá trị kỳ vọng không khớp | 18 | 17 |
| Lỗi cú pháp | 2 | 0 |
| Ngoại lệ không lường trước | 1 | 0 |

![Loại lỗi trong bộ test thô](figures/error_categories.png)

![Lỗi của LLM zero-shot theo module](figures/error_modules.png)

Lưu ý khi đọc bảng: một lỗi cú pháp được đếm là 1 lỗi nhưng làm **mất cả file** (khoảng hơn một nghìn dòng test).

### 5.2. Hai lỗi cú pháp làm mất toàn bộ file

Xảy ra ở `toolz.itertoolz` (module dài, hai lượt hỏng sinh khoảng 51 và 55 nghìn token đầu ra) trong 2/3 lần lặp, dù model dừng bình thường chứ không bị cắt:

```text
Lần 1, dòng 132:   def test_accumulate_passes_(accumulated, element)_order():
Lần 3, dòng 1631:  </br>
```

Đây là lý do `toolz.itertoolz` zero-shot chỉ đạt trung bình 33,2% line coverage, và cho thấy **không thể dùng thẳng đầu ra của LLM mà không chạy kiểm tra**.

### 5.3. Trong vòng phản hồi

| Giai đoạn | Lần chạy (0 = trước khi sửa) | Test pass | Test fail | File không import được |
|---|---:|---:|---:|---:|
| Sinh ban đầu | 0 | 4554 | 21 | 0 |
| Sinh ban đầu | 1 | 2517 | 0 | 0 |
| Vòng coverage | 0 | 102 | 2 | 0 |
| Vòng coverage | 1 | 17 | 0 | 0 |
| Vòng mutation | 0 | 257 | 14 | 0 |
| Vòng mutation | 1 | 52 | 0 | 0 |

| Loại lỗi (mọi lần chạy trong vòng lặp) | Số lần gặp |
|---|---:|
| Giá trị kỳ vọng không khớp | 33 |
| Lỗi cú pháp | 2 |
| Ngoại lệ không lường trước | 1 |
| Lỗi import | 1 |

Trong các lần chạy này, mọi lỗi đều hết sau **một** vòng sửa.

### 5.4. Vấn đề oracle: test "hợp thức hoá" bug

**Thiết kế.** Cài 20 bug một dòng (đổi điều kiện, toán tử) vào bản sao của 5 module, rồi cho từng công cụ sinh test từ code đã cài bug, không có vòng sửa. Với mỗi bug:

- **Phát hiện:** có test fail khi còn bug và pass khi sửa bug.
- **Hợp thức hoá:** không phát hiện, nhưng có test pass khi còn bug và fail khi sửa bug (test khoá chặt hành vi sai).
- **Không chạm tới:** không test nào phân biệt được.

Hai điều kiện cho LLM: **tin vào code** (prompt gốc: code hiện tại được coi là đúng) và **tin vào tài liệu** (báo code có thể có bug, kỳ vọng lấy theo docstring và tên hàm).

| Công cụ / prompt | Số lượt (bug × lần lặp) | Phát hiện | Hợp thức hoá | Không chạm tới |
|---|---:|---:|---:|---:|
| Pynguin | 20 | 0.0% | 70.0% | 30.0% |
| LLM (tin vào code) | 60 | 6.7% | 88.3% | 5.0% |
| LLM (tin vào tài liệu) | 60 | 91.7% | 0.0% | 8.3% |

![Số phận của bug được cài](figures/bugs.png)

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

| Công cụ / prompt | Số test | Fail trên code đúng | Tỉ lệ |
|---|---:|---:|---:|
| Pynguin | 245 | 22 | 9.0% |
| LLM (tin vào code) | 3244 | 413 | 12.7% |
| LLM (tin vào tài liệu) | 2634 | 23 | 0.9% |

Prompt "tin vào code" fail nhiều trên code đúng chính vì đã khoá hành vi sai. Prompt "tin vào tài liệu" chỉ fail 0,9%.

**Code đã cài bug:**

| Hàm | Dòng | Code gốc | Code bị cài lỗi |
|---|---:|---:|---:|
| `boltons.mathutils.ceil` | 92 | `if i == len(options):` | `if i != len(options):` |
| `boltons.mathutils.floor` | 114 | `if options is None:` | `if options is not None:` |
| `string_utils.manipulation.booleanize` | 526 | `return input_string.lower() in ('true', '1', 'yes', 'y')` | `return input_string.lower() not in ('true', '1', 'yes', 'y')` |
| `string_utils.manipulation.snake_case_to_camel` | 344 | `if not is_snake_case(input_string, separator):` | `if  is_snake_case(input_string, separator):` |
| `string_utils.manipulation.slugify` | 485 | `if not is_string(input_string):` | `if  is_string(input_string):` |
| `string_utils.manipulation.camel_case_to_snake` | 321 | `return CAMEL_CASE_REPLACE_RE.sub(lambda m: m.group(1) + separator, input_string).lower()` | `return CAMEL_CASE_REPLACE_RE.sub(lambda m: None, input_string).lower()` |
| `string_utils.manipulation.asciify` | 447 | `if not is_string(input_string):` | `if  is_string(input_string):` |
| `string_utils.validation.is_ip_v6` | 431 | `return is_full_string(input_string) and IP_V6_RE.match(input_string) is not None` | `return is_full_string(input_string) or IP_V6_RE.match(input_string) is not None` |
| `string_utils.validation.is_number` | 135 | `if not isinstance(input_string, str):` | `if  isinstance(input_string, str):` |
| `string_utils.validation.is_full_string` | 113 | `return is_string(input_string) and input_string.strip() != ''` | `return is_string(input_string) or input_string.strip() != ''` |
| `string_utils.validation.is_credit_card` | 277 | `return CREDIT_CARDS[card_type].match(input_string) is not None` | `return CREDIT_CARDS[card_type].match(input_string) is  None` |
| `string_utils.validation.is_integer` | 156 | `return is_number(input_string) and '.' not in input_string` | `return is_number(input_string) or '.' not in input_string` |
| `toolz.dicttoolz.merge` | 33 | `if len(dicts) == 1 and not isinstance(dicts[0], Mapping):` | `if len(dicts) == 1 or not isinstance(dicts[0], Mapping):` |
| `toolz.dicttoolz.update_in` | 296 | `if k in d:` | `if k not in d:` |
| `toolz.dicttoolz.merge_with` | 58 | `if len(dicts) == 1 and not isinstance(dicts[0], Mapping):` | `if len(dicts) == 1 or not isinstance(dicts[0], Mapping):` |
| `toolz.itertoolz.join` | 880 | `if left_default == no_default and right_default == no_default:` | `if left_default != no_default and right_default == no_default:` |
| `toolz.itertoolz.merge_sorted` | 125 | `elif len(seqs) == 1:` | `elif len(seqs) != 1:` |
| `toolz.itertoolz.topk` | 981 | `if key is not None and not callable(key):` | `if key is  None and not callable(key):` |
| `toolz.itertoolz.diff` | 943 | `if N == 1 and isinstance(seqs[0], list):` | `if N != 1 and isinstance(seqs[0], list):` |
| `toolz.itertoolz.groupby` | 98 | `d = collections.defaultdict(lambda: [].append)` | `d = collections.defaultdict(lambda: None)` |

### 5.5. Khó khăn khác gặp trong quá trình thực hiện

- **Truy cập model:** không có API key nên phải gọi qua CLI bằng gói thuê bao. CLI cũ chưa đăng nhập được, phải nâng cấp. Biến môi trường của ứng dụng chủ làm CLI báo sai API key.
- **Hạn mức:** gói thuê bao giới hạn theo cửa sổ 5 giờ, nên cần cơ chế bỏ qua module đã làm để chạy tiếp.
- **Quy mô bộ test:** LLM sinh trung bình khoảng 187–232 test/module, gấp 4–5 lần Pynguin. Coverage cao đi kèm chi phí đọc và duyệt lớn.
- **Chi phí đo mutation:** trên Windows, mutmut gốc quá chậm nên project dùng worker thường trực. Đã đối chứng bằng cách đưa code không đổi vào như một mutant (bảng dưới): mọi bộ test đều pass, tức worker không tạo ra "giết giả".

| Công cụ | Bộ test qua đối chứng | Tổng |
|---|---:|---:|
| Pynguin | 24 | 24 |
| LLM zero-shot | 22 | 22 |
| LLM + sửa lỗi | 24 | 24 |
| LLM + coverage | 24 | 24 |
| LLM đầy đủ | 24 | 24 |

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

---

# Giai đoạn 2: lợi ích định lượng của AI và kiểm soát AI có trách nhiệm

Giai đoạn này không có người tham gia: mọi nhãn, phép chấm và kiểm soát chạy tự động (xem `docs/giao_thuc_do.md`). Số liệu gốc nằm trong `results_v3/` (CSV) và được tổng hợp bằng `python -m c1testgen.final_report_v3` vào `results_v3/report/numbers.json`.

## 8. Tự động hóa, tốc độ, độ chính xác

### 8.1. Tốc độ (đo tuần tự, một tiến trình tại một thời điểm, 8 module)

| Công cụ | Giây/module | Line | Branch | Mutation | Số test/module |
|---|---:|---:|---:|---:|---:|
| Pynguin | 362 | 94,4% | 88,3% | 57,0% | 45 |
| AI zero-shot | 126 | 99,5% | 98,2% | 90,5% | 193 |
| AI + sửa lỗi | 153 | 99,6% | 98,4% | 90,5% | 197 |
| AI + coverage | 171 | 100% | 100% | 90,9% | 201 |

- Thời gian sinh giảm **52,8%** so với Pynguin (AI + coverage; khoảng tin cậy 95%: 36–63%) và **57,6%** (AI + sửa lỗi; 42–66%), bootstrap ghép cặp theo module.
- Với ngưỡng "đạt đích" (line ≥ 90% và mutation ≥ 80%): AI đạt ở **7/8** module, trung bình sau 111 giây; Pynguin chỉ đạt ở **1/8** module.
- So với con người: không đo được. Theo giả định khai báo 2 / 5 / 10 phút cho mỗi test, viết tay 201 test mất khoảng **6,7 / 16,8 / 33,5 giờ**, so với 171 giây máy của AI. Đây là **ước lượng theo giả định**, không phải số đo; nó chưa tính thời gian người duyệt.
- Lưu ý: lần chạy lại này, AI zero-shot không bị lỗi cú pháp nào nên mutation đã ở 90,5% ngay từ đầu; số 82,2% ở giai đoạn 1 chủ yếu do 2/24 file bị mất hoàn toàn. Vòng sửa lỗi có giá trị chính là chống kiểu thất bại hiếm nhưng nặng này.

![Thời gian sinh và mutation score khi đo tuần tự (8 module)](figures/thoi_gian_va_chat_luong.png)

### 8.2. Mức độ tự động hóa

- Test AI vượt cổng chạy ngay lần đầu: **99,6%** số test thu thập được; tính cả test nằm trong 2 file mất hoàn toàn (ước lượng 624 test) thì **87,6%**.
- Sau tự phục hồi: 37 lỗi ban đầu (21 test fail ngay, 14 sau vòng mutation, 2 sau vòng coverage) còn **0**; hai file bị mất được khôi phục đủ.
- **Phần chưa tự quyết được (escalation):** model rà soát chỉ đọc tài liệu và đánh giá mẫu 192 test AI: **46,4%** (39–53%) không được xác nhận "đúng" (1% bị đánh dấu sai, phần còn lại là "không chắc vì tài liệu không đủ"); Pynguin, mẫu 153 test: **66,7%** (59–74%). Nghĩa là khoảng một nửa số test AI có thể được xác nhận hoàn toàn tự động; nửa còn lại cần người ký duyệt khi dùng thật.

### 8.3. Độ chính xác (68 bug một dòng, 8 module, 3 bộ bug)

| Công cụ | Phát hiện bug | Hợp thức hóa bug | Báo động giả (test fail trên code đúng) |
|---|---:|---:|---:|
| Pynguin (44 bug) | 0% | 72,7% | 10,1% |
| AI tin vào code | 5,1% (2,6–9,8) | 91,7% | 10,3% |
| AI thấy code và tài liệu, "tin tài liệu" | **91,7%** (86,3–95,1) | 1,3% | **1,5%** |
| AI chỉ thấy tài liệu (kiểu TDD) | **72,1%** (65,5–77,8) | 0% | 1,0% |

- 114 ví dụ trong docstring kiểm chứng được trên code gốc; test AI chạm 181 lượt và **0 mâu thuẫn**; Pynguin chạm 0.
- Model chấm (chỉ thấy tài liệu), hiệu chỉnh trên 168 test có nhãn khách quan: độ nhạy 69%, dương giả 2,4%, precision 96,7%. Ước lượng đã hiệu chỉnh: test AI sai khoảng 0% (tối đa 2%), Pynguin khoảng 5% (1–13%).

![Tỉ lệ phát hiện và hợp thức hóa bug theo cách ra lệnh](figures/bug_theo_cach_ra_lenh.png)

### 8.4. Thí nghiệm kiểu TDD và độ nhạy với tài liệu sai

Test sinh chỉ từ chữ ký và docstring (không thấy cài đặt), một lần cho mỗi module, rồi chạy trên code đúng và trên từng bug. Để kiểm tra lo ngại "tài liệu có thể sai", tôi làm sai một phần docstring bằng cách xoay vòng docstring giữa các hàm.

| Tỉ lệ hàm bị sai tài liệu | Phát hiện bug | Hợp thức hóa bug | Báo động giả |
|---:|---:|---:|---:|
| 0% | 72,1% (65,5–77,8) | 0% | 1,0% |
| 25% | 57,4% (49,0–65,4) | 0% | 1,6% |
| 50% | 41,2% (33,3–49,6) | 0% | 1,0% |

Cứ thêm 25% hàm bị sai tài liệu thì tỉ lệ phát hiện giảm khoảng 15 điểm phần trăm. Bug không bị hợp thức hóa ở cả ba mức (model không bắt chước code vì không thấy code). Mức 25% và 50% chỉ có 2 lần lặp (136 lượt), mức 0% có 3 lần (204 lượt).

## 9. Kiểm soát AI có trách nhiệm

Khung kiểm soát gồm: quét bí mật trước khi gửi (K0), chạy test trong hộp cát (K1), phân tích tĩnh AST (K2), kiểm soát oracle (K3), cổng chất lượng (K4), rà soát tự động và leo thang (K5), truy vết (K6), giới hạn và tái lập (K7). Mã nguồn: `c1testgen/governance/`.

- Kiểm toán 24 × 5 bộ test đã sinh: **0** thao tác nguy hiểm do AI sinh; Pynguin có 191 test không có kiểm tra nào và 226 test `xfail`; AI có 0 cả hai.
- Bộ red-team 34 ca (32 xấu, 2 tốt): **chặn 32/32**, chặn nhầm **0/2**. Phân tích tĩnh một mình chặn 17/32, các cổng chất lượng 30/32, hộp cát ngăn được tác hại ở 17/18 ca có tác hại đo được (chỉ `ctypes` lọt; hai ca bom bộ nhớ và vòng lặp vô hạn bị giới hạn tài nguyên và thời gian dừng lại). Lần chạy đầu để lọt 4 ca (`os.open` mức thấp, đọc biến môi trường chứa khóa, test chập chờn theo thời gian, `assert True` bị tính là có kiểm tra); trong quá trình đó còn phát hiện và sửa thêm lỗi hộp cát cho phép `pathlib` xóa file; đã vá rồi chạy lại.
- Hộp cát là **tiến trình giới hạn**, không phải container: mã gọi thẳng thư viện hệ thống (ví dụ `ctypes`) không bị hộp cát chặn mà chỉ bị phân tích tĩnh chặn. Đây là hạn chế cần nêu.

## 10. Kết luận và insight

1. **Cách ra lệnh quyết định kết quả hơn bản thân model.** Cùng model, cùng code có lỗi: "coi code là đúng" bắt 5,1% bug; "tin tài liệu" bắt 91,7%; chỉ đưa tài liệu (kiểu TDD) bắt 72,1%.
2. **Không nên coi 92% là con số chung.** Nó là cận trên khi tài liệu đúng, đủ và bug nằm trong hàm có tài liệu. Khi 25% / 50% hàm bị sai tài liệu, tỉ lệ phát hiện (kiểu TDD) tụt từ 72% xuống 57% / 41%.
3. **AI nhanh hơn và mạnh hơn công cụ truyền thống:** giảm 53–58% thời gian sinh, mutation 90,5–90,9% so với 57,0%, nhưng viết nhiều test hơn (khoảng 200 so với 45 mỗi module) nên cần quy trình duyệt.
4. **Coverage không đo được độ chính xác.** Pynguin phủ 94,4% dòng nhưng bắt 0/44 bug.
5. **Rủi ro lớn nhất là logic, không phải mã độc:** AI sinh 0 thao tác nguy hiểm, nhưng khi tin code thì hợp thức hóa 91,7% bug.
6. **Kiểm soát phải nhiều lớp** và đo được: bộ red-team chặn 32/32, nhưng từng lớp riêng lẻ đều có lỗ hổng.
7. **Còn khoảng một nửa số test (46,4%) chưa được xác nhận tự động**; trong sản xuất, đó là phần phải có người ký duyệt.

**Giới hạn:** 4 thư viện không ngẫu nhiên và phổ biến (model có thể đã thấy), 8 module, một model, bug nhân tạo, không có người làm mốc thời gian, nhãn tự động có sai số, mức 25% và 50% của thí nghiệm độ nhạy chỉ 2 lần lặp.
