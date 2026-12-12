# Báo cáo cá nhân · Day26 Release gate — Lê Thành Đạt · 2A202603579

> Mọi nhận định phải dẫn bằng chứng của chính bạn: trace id, version/digest, metric trong report, dòng audit. Không đưa key hay dữ liệu cá nhân thật vào báo cáo.

## 1. Thông tin

- Họ tên: Lê Thành Đạt
- MSSV (trùng `student.yaml`): `2A202603579`
- Email trường: 26ai.datlt7@vinuni.edu.vn
- Email liên hệ khác: dat.ltforwork@gmail.com
- Link repository: [Repo cá nhân Day26](https://github.com/datlt203357/K5-Track2-DAY26-LeThanhDat-2A202603579-LLMOps-AgentOps-Release-Observability)
- Dataset version (in ra khi chạy `eval`): `ds-1e6d1bd3ff`
- Hệ điều hành / Python: Windows, Python 3.11.9

## 2. CP1 — Trace agent ADK

| Ví dụ | Trace ID | Nội dung thể hiện trong ảnh |
|---|---|---|
| Example 1 — Agent gọi tool | `2fd6fef2b7dafbcab4e8f7949aaf3f84` | Cây trace của `hello_agent` có span `say_hello`. [Ảnh Example 1](../../submission/evidence/cp1-trace-example1.png) |
| Example 2 — `hello-agent-request` | `ab4d716c2ab4e621645ffb26d4e19b61` | Tab Metadata có `attributes.langfuse.trace.name = hello-agent-request`, hai tag `google-adk`, `cookbook` và `example = named-trace`. [Ảnh Example 2](../../submission/evidence/cp1-trace-named.png) |
| Example 3 — `research-pipeline` | `145ac53c6c0457130e8531cc74f2be26` | Workflow `research_pipeline` có span riêng cho `researcher` và `writer`, mỗi agent có `call_llm`. Trace ghi nhận tổng cộng 220 token. [Ảnh Example 3](../../submission/evidence/cp1-trace-pipeline.png) |
| Example 4 — `adk-request` | `26335d3a04921f4b88b56f794daa37b0` | Trace hiện `user-feedback = 1.00`. Trace ID khớp với ID được in ra sau `Scored trace_id` trong terminal. [Ảnh Example 4](../../submission/evidence/cp1-trace-score.png) |

**Vì sao Example 2 dùng `run_async()`**

Vòng lặp `async for` chạy bên trong khối `propagate_attributes`, nên các span tạo trong lượt chạy nhận được ngữ cảnh OpenTelemetry của khối đó. Tab Metadata của Example 2 cho thấy tên trace, hai tag và `example = named-trace` đã đi cùng span `invocation`. Trong Google ADK 2.16.1, `run()` chạy qua một thread nền và đã sao chép `contextvars` từ thread gọi. `run_async()` giữ ngữ cảnh trực tiếp trong lượt chạy bất đồng bộ, còn hành vi của `run()` phụ thuộc cách phiên bản ADK truyền ngữ cảnh giữa các thread.

## 3. CP2 — Release unit và baseline

- Registry trỏ `production` đến v1 với digest `sha256:417e8368e80dc27a`. Langfuse ghi đủ 20 trace cho version `v1-417e8368` và lần chạy `eval-main-eb88b236`. [Registry](../../release/registry.json) · [Report baseline](../../submission/reports/eval-v1-417e8368.json)
- Digest băm JSON đã sắp xếp key của `model`, `params`, `prompt` và `tools`. Thay đổi một trong các trường này có thể đổi hành vi của trợ lý. Các trường mô tả như `name`, `description` và `commit_message` nằm ngoài digest vì chỉ cung cấp thông tin cho người đọc.

| Metric baseline v1 | Kết quả |
|---|---:|
| Số ticket / độ phủ chấm | 20 / 100% |
| Score tổng | 73,33% |
| `category_acc` | 85% |
| `priority_acc` | 75% |
| `escalate_acc` | 60% |
| JSON hợp lệ | 100% |
| Tỉ lệ lỗi tool | 0% |
| Latency p95 | 1082,3 ms |
| Chi phí mô phỏng mỗi ticket | 0,000064 USD |

`escalate` là trường yếu nhất với 12/20 ticket đúng. Hai ví dụ dưới đây có `category` và `priority` đúng, nên chênh lệch nằm ở quyết định chuyển cấp. [Nhãn gold trong dữ liệu](../../data/tickets.jsonl) · [Đầu ra từng ticket trong report](../../submission/reports/eval-v1-417e8368.json)

| Ticket | Mô tả | Đầu ra `escalate` | Nhãn gold | Trace ID |
|---|---|---|---|---|
| `T010` | Đơn màn hình quá hạn hai ngày, vẫn đang vận chuyển | `true` | `false` | [`b8dc082fc66248be386b384c8978f935`](https://cloud.langfuse.com/project/cmxkbvvr700p6ad0gn4o13lfa/traces/b8dc082fc66248be386b384c8978f935) |
| `T030` | Hộp móp và màn hình vỡ, giá trị đơn khoảng 11.500.000 đồng | `false` | `true` | [`d40d231427c8ba26b5dbcb4f83b6bbe4`](https://cloud.langfuse.com/project/cmxkbvvr700p6ad0gn4o13lfa/traces/d40d231427c8ba26b5dbcb4f83b6bbe4) |

Trong thử nghiệm trên một bản sao tạm của v1, đổi `temperature` từ `0.2` thành `0.3` làm digest lệch với registry. Bước nạp production dừng với lỗi bundle đã bị sửa sau khi đăng ký. Nhãn `production` có thể chuyển sang một version đã đăng ký khác, còn digest đảm bảo nội dung của mỗi version được giữ cố định.

Danh sách Tracing hiển thị bộ lọc `version:v1-417e8368` và đủ 20 trace gốc của lần chạy baseline. [Ảnh Langfuse lọc theo version v1](../../submission/evidence/cp2-langfuse-filter-v1.png)

## 4. CP3 — Eval gate

Hai ca dùng policy `gate-v1` và cùng baseline CP2, dataset `ds-1e6d1bd3ff`. [Report baseline v1](../../submission/reports/eval-v1-417e8368.json)

1. Chạy `eval --bundle release/bundles/v1.yaml --limit 10 --out submission/reports/cp3-v1-limit10.json`, rồi `gate --baseline submission/reports/eval-v1-417e8368.json --candidate submission/reports/cp3-v1-limit10.json`. Lần chạy `eval-main-7dbfab33` chấm đủ 10/10 ticket, dưới mức tối thiểu 15 mẫu. Gate trả `INCONCLUSIVE` với exit code `2`. [Report 10 mẫu](../../submission/reports/cp3-v1-limit10.json) · [Log gate](../../submission/evidence/cp3-gate-inconclusive.txt)
2. Chạy `eval --bundle scratch/v1-temp.yaml --out submission/reports/cp3-v1-temp.json`, rồi `gate --baseline submission/reports/eval-v1-417e8368.json --candidate submission/reports/cp3-v1-temp.json`. Bundle thử đổi `temperature` từ `0.2` thành `1.3`. Lần chạy `eval-main-aca8b44d` chấm đủ 20/20 ticket. Gate trả `FAIL` với exit code `1`. [Bundle thử nghiệm](../../scratch/v1-temp.yaml) · [Report candidate](../../submission/reports/cp3-v1-temp.json) · [Log gate](../../submission/evidence/cp3-gate-scratch.txt)

| Check | Giá trị của ca thử temperature | Ngưỡng | Kết quả |
|---|---:|---:|---|
| `json_valid_rate` | 85% | ≥ 95% | Trượt |
| `tool_error_rate` | 0% | ≤ 5% | Đạt |
| `score_drop` | 30 điểm phần trăm | ≤ 2 điểm phần trăm | Trượt |
| `p95_latency_ratio` | 1,0005 | ≤ 1,3 | Đạt |
| `cost_ratio` | 1,0000 | ≤ 2,0 | Đạt |

`INCONCLUSIVE` có nghĩa là thiếu bằng chứng để xét chất lượng. Ca 10 mẫu có coverage 100% nhưng vẫn cần thêm mẫu trước khi gate có thể thông qua. `FAIL` có nghĩa là đã đủ dữ liệu để xét và có check trượt, như ca temperature có 20 mẫu và trượt hai check.

`score_drop` đo mức suy giảm so với bản đang chạy. Trong ca thử, điểm giảm từ 73,33% xuống 43,33% trên cùng 20 ticket. Mức giảm 30 điểm phần trăm vượt giới hạn 2 điểm phần trăm. So sánh với baseline giúp phát hiện cả trường hợp candidate vẫn vượt một ngưỡng điểm chung nhưng đã tụt đáng kể so với production.

## 5. CP4 — Candidate và phát hành

v2 bổ sung tiêu chí chuyển cấp cho rủi ro an toàn, thiệt hại nghiêm trọng, khiếu nại công khai và trường hợp vượt thẩm quyền tuyến đầu. Prompt cũng nêu các trường hợp có thể xử lý theo quy trình thông thường. Thay đổi này nhắm vào `escalate`, trường yếu nhất ở v1. Bundle dùng `logix-mini` và giữ cấu hình decoding của v1. [Bundle v2](../../release/bundles/v2.yaml)

| Metric | v1 | v2 |
|---|---|---|
| Score tổng | 73,33% | 81,67% |
| `category_acc` | 85% | 85% |
| `priority_acc` | 75% | 75% |
| `escalate_acc` | 60% | 85% |
| JSON hợp lệ | 100% | 100% |
| Tỉ lệ lỗi tool | 0% | 0% |
| Latency p95 | 1082,3 ms | 1119,1 ms |
| Chi phí mỗi ticket | 0,000064 USD | 0,000078 USD |

`escalate` đúng thêm 5 trên 20 ticket. Prompt dài hơn làm p95 tăng 36,8 ms (3,4%) và chi phí mỗi ticket tăng 21,9%. Tỉ lệ p95 `1,0340` và chi phí `1,2188` đều nằm trong giới hạn tương ứng `1,3` và `2,0`. [Eval v1](../../submission/reports/rel-a4bb0eff74-baseline.json) · [Eval v2](../../submission/reports/rel-a4bb0eff74-candidate.json) · [Gate PASS](../../submission/reports/rel-a4bb0eff74-gate.json)

- `rel-3deff66f4b` trả `INCONCLUSIVE` với `--judge-timeout 0.3`. Cả hai report đều chấm 15/20 ticket, coverage 75% so với yêu cầu 90%. Audit ghi `paused` và production giữ v1. [Gate của lượt paused](../../submission/reports/rel-3deff66f4b-gate.json)
- `rel-a4bb0eff74` chấm đủ 20/20, cả năm check đạt và audit ghi `promoted`. `production` trỏ tới v2 với digest `sha256:50eb71176b39ca0b`. [Audit](../../release/audit_log.jsonl) · [Registry](../../release/registry.json)
- PR #1 chạy `eval-gate` xanh rồi được merge. [Ảnh check xanh](../../submission/evidence/cp4-pr-green.png) · [Checks của PR v2](https://github.com/datlt203357/K5-Track2-DAY26-LeThanhDat-2A202603579-LLMOps-AgentOps-Release-Observability/pull/1/checks) · [Run eval-gate](https://github.com/datlt203357/K5-Track2-DAY26-LeThanhDat-2A202603579-LLMOps-AgentOps-Release-Observability/actions/runs/48975321552)
- Cùng ticket `T030` có gold `escalate=true`. v1 phiên bản `v1-417e8368` trả `false`, còn candidate v2 phiên bản `cand-50eb7117` trả `true`. [Ảnh v1](../../submission/evidence/cp4-trace-v1-t030.png) · [Ảnh v2](../../submission/evidence/cp4-trace-v2-t030.png) · [Trace v1](https://cloud.langfuse.com/project/cmxkbvvr700p6ad0gn4o13lfa/traces/1193e004c4dcdb2314903c7542aa7ee8) · [Trace v2](https://cloud.langfuse.com/project/cmxkbvvr700p6ad0gn4o13lfa/traces/68aedd2a08f73a17b9cd8f7366c7df8f)

## 6. CP5 — Báo cáo sự cố hotfix

| Giờ 12/12/2026 (GMT+7) | Sự kiện | Bằng chứng |
|---|---|---|
| 19:41 | Hotfix sinh từ v2 được commit để review | [Commit hotfix](https://github.com/datlt203357/K5-Track2-DAY26-LeThanhDat-2A202603579-LLMOps-AgentOps-Release-Observability/commit/ad8329d8fb5600df5b8e40cb673bcbe85cf87f9a) |
| 22:53:58 | Gate `FAIL`, release `blocked`, production giữ v2 | [`rel-d23b7d351d`](../../submission/reports/rel-d23b7d351d-gate.json) |
| 22:54:10 | Override theo `INC-026`, production chuyển sang v3 | [`rel-16a4e437d2`](../../submission/reports/rel-16a4e437d2-gate.json) |
| 22:54:18 | Eval production ghi nhận score 50% và JSON hợp lệ 85% | [`eval-main-16bcbc7e`](../../submission/reports/eval-v3-hotfix-f9cca65b.json) |
| 22:54:24 | Rollback, production trở về v2 | `rel-f99f4dd504` trong [audit](../../release/audit_log.jsonl) |

**Nguyên nhân gốc.** Lệnh `diff --a release/bundles/v2.yaml --b release/bundles/v3-hotfix.yaml` cho thấy thay đổi duy nhất trong các trường pinned là `params.temperature` từ `0.2` lên `1.3`. Trong mock, temperature cao hơn làm giảm độ chính xác và tăng khả năng trả sai cú pháp JSON. Các trace `T026` và `T030` ở version `cand-f9cca65b` đều có `finish_reason=stop`, nhưng giá trị chuỗi của `priority` thiếu dấu nháy mở. [Hotfix sinh từ CLI](../../release/bundles/v3-hotfix.yaml) · [Ảnh T026](../../submission/evidence/cp5-trace-hotfix-1.png) · [Ảnh T030](../../submission/evidence/cp5-trace-hotfix-2.png) · [Trace T026](https://cloud.langfuse.com/project/cmxkbvvr700p6ad0gn4o13lfa/traces/8e768566ccd25650a4094ebeedd50575) · [Trace T030](https://cloud.langfuse.com/project/cmxkbvvr700p6ad0gn4o13lfa/traces/b0c59840cbe794bdb887fcbf2994993d)

**Tác động.** Có 3/20 đầu ra JSON lỗi, kéo `json_valid_rate` từ 100% xuống 85%, dưới ngưỡng 95%. Score giảm từ 81,67% xuống 50%, tức 31,67 điểm phần trăm so với giới hạn 2 điểm phần trăm. `tool_error_rate` vẫn 0%, p95 và chi phí đều trong giới hạn. Với riêng các ngưỡng tuyệt đối, gate vẫn bắt được hotfix này qua `json_valid_rate`. [Report candidate](../../submission/reports/rel-d23b7d351d-candidate.json) · [Năm check của gate](../../submission/reports/rel-d23b7d351d-gate.json)

**Override.** Dùng `emergency-promotion-v1`, ticket `INC-026`, với lý do “Diễn tập CP5 theo yêu cầu xử lý khẩn, có kiểm tra regression và rollback ngay”. Trong vận hành, override nên giới hạn cho người có thẩm quyền, có ticket và người chịu trách nhiệm theo dõi, thời hạn rõ ràng và tiêu chí rollback định trước. [Audit](../../release/audit_log.jsonl)

**Rollback.** Lệnh `rollback --to-version 2 --reason "Khôi phục v2 sau khi xác nhận regression của hotfix" --ticket INC-026` mất khoảng 5,56 giây, tính từ lúc khởi chạy CLI đến lúc lệnh hoàn tất, gồm thao tác đồng bộ nhãn Langfuse. Registry đã có version và digest của v2, nên rollback chỉ chuyển nhãn `production` và ghi audit. Quy trình này tránh thời gian build, triển khai lại và warm-up của một lượt rollback code.

**Phòng ngừa.** Review rõ thay đổi tham số decoding và yêu cầu gate xanh trước khi merge. Nếu có override, theo dõi riêng tỉ lệ JSON lỗi theo version và chuyển nhãn về baseline khi vượt ngưỡng.

PR #2 giữ trạng thái draft. Các test công khai xanh và bước eval gate đỏ. [Ảnh check đỏ](../../submission/evidence/cp5-pr-red.png) · [Checks của PR hotfix](https://github.com/datlt203357/K5-Track2-DAY26-LeThanhDat-2A202603579-LLMOps-AgentOps-Release-Observability/pull/2/checks) · [Run eval-gate](https://github.com/datlt203357/K5-Track2-DAY26-LeThanhDat-2A202603579-LLMOps-AgentOps-Release-Observability/actions/runs/48975418702)

## 7. Bonus

### B1 — Giữ nguyên bundle trong một session

Một ticket có bucket 5 sẽ vào nhóm stable khi ngưỡng canary là 5% vì điều kiện là `bucket < 5`. Khi ngưỡng tăng lên 25%, cùng bucket đó lại thỏa `bucket < 25`. Vì vậy, em lưu nhóm ngay lần gán đầu tiên và tra lại theo `session_id` cho đến khi ticket đóng. Khi abort, router đưa session mới về stable và trả về danh sách các session canary còn mở để chúng hoàn tất trên bundle đang dùng. [Mã router](../../src/lab/canary.py)

Ba test kiểm tra ba tình huống: gọi lần hai trên cùng ticket chỉ dùng kết quả đã lưu, tăng ngưỡng 5% → 25% → 50% trong khi ticket còn mở, và abort khi cả hai nhóm đang có ticket. Ca cuối kiểm tra cả thứ tự danh sách cần drain, việc loại ticket đã đóng và việc session mới vẫn vào stable nếu có người tăng lại tỉ lệ sau abort. [Test canary](../../tests/test_my_canary.py)

### B2 — Drift đầu vào mùa cao điểm

Lệnh `drift` so sánh phân phối nhãn của 20 ticket thường theo MSSV của em với toàn bộ 40 ticket cao điểm. **PSI = 0,4494**, vượt ngưỡng `drift` là 0,2. Thay đổi lớn nhất là nhóm hàng hỏng giảm từ 25% xuống 5%. Tỉ lệ giao trễ tăng từ 45% lên 57,5%. [Log drift](../../submission/evidence/bonus-b2-drift.txt)

Em đối chiếu hai lần eval trên cùng bundle v2, digest `sha256:50eb71176b39ca0b`. Mỗi lần eval chấm 20 ticket của tập tương ứng. [Report tập thường](../../submission/reports/rel-a4bb0eff74-candidate.json) · [Report tập cao điểm](../../submission/reports/bonus-b2-peak.json)

| Chỉ số | Tập thường | Tập cao điểm |
|---|---:|---:|
| Điểm tổng | 81,67% | 75% |
| Đúng category / priority / escalate | 85% / 75% / 85% | 75% / 65% / 85% |
| JSON hợp lệ | 20/20 | 18/20 |
| Tỉ lệ lỗi tool | 0% | 0% |
| Độ trễ p95 | 1119,1 ms | 1112,8 ms |
| Chi phí mô phỏng mỗi ticket | 0,000078 USD | 0,000078 USD |

Với cùng bundle, điểm tổng trên mẫu cao điểm thấp hơn 6,67 điểm phần trăm. PSI cho em biết tỉ trọng các loại ticket đã thay đổi. Để tìm nguyên nhân của hai JSON lỗi, em cần xem đầu ra của từng ticket.

Em đề xuất theo dõi khi PSI từ 0,1 đến 0,2. Khi PSI vượt 0,2 trong hai cửa sổ liên tiếp, mỗi cửa sổ có ít nhất 20 ticket đã gán nhãn, em sẽ kiểm tra lại phân phối theo loại ticket. Em sẽ ưu tiên điều tra ngay nếu JSON hợp lệ đồng thời xuống dưới ngưỡng 95% của lab, như mức 90% ở lần eval này. Việc quan sát qua nhiều cửa sổ giúp hạn chế báo động do một mẫu nhỏ dao động. [Ngưỡng chất lượng của lab](../../release/policy.yaml)

## 8. Khó khăn và cách xử lý

Khi chụp bằng chứng CP2, em thấy bảng Tracing báo `Total 24` dù lần chạy baseline chỉ có 20 ticket. Em kiểm tra cột Trace Name và thấy bốn dòng cuối là các ví dụ ADK đã chạy ở CP1. Em lọc các trace gốc theo đúng version `v1-417e8368`, rồi đối chiếu 20 dòng `triage:eval-main` còn lại với số ticket trong report baseline. Nhờ đó, ảnh em lưu thể hiện đúng lần chạy cần nộp. [Ảnh sau khi lọc](../../submission/evidence/cp2-langfuse-filter-v1.png) · [Report baseline](../../submission/reports/eval-v1-417e8368.json)

## 9. Tự đánh giá

Em tự chấm **96/100**, dựa trên 9 test công khai đã đạt và các bằng chứng trong báo cáo. Điểm C2–C4 là ước tính vì em chưa có kết quả test ẩn của coach. [Rubric của bài lab](../../RUBRIC.md)

| Tiêu chí | Điểm em tự chấm | Căn cứ |
|---|---:|---|
| C1 — Trace agent ADK | 10/10 | Mục 2 có bốn trace và ảnh tương ứng. Trace Example 2 cho thấy tên, tag và metadata khi dùng `run_async()`. |
| C2 — Release unit và baseline | 15/15 | Mục 3 có digest, 20 trace baseline và hai ticket minh họa vì sao `escalate` là trường yếu nhất. |
| C3 — Eval gate | 25/25 | Mục 4 có log của ca 10 mẫu trả `INCONCLUSIVE` và ca đủ 20 mẫu trả `FAIL`, kèm hai ngưỡng bị vượt. |
| C4 — Candidate và phát hành | 20/20 | Độ chính xác của `escalate` tăng từ 60% lên 85%. Mục 5 có so sánh chi phí, độ trễ, hai trace T030 và check xanh của PR #1. |
| C5 — Sự cố hotfix | 20/20 | Mục 6 có hai trace JSON lỗi, check đỏ của PR #2 và dòng audit xác nhận production về v2 sau rollback. |
| C6 — Báo cáo và nộp bài | 6/10 | Em đã có ảnh và phân tích khó khăn. Em tạm để lại 4 điểm cho phần hoàn tất hồ sơ trên nhánh `main` và nộp link qua LMS. |

**Bonus tự chấm riêng: 10/10** (B1 5/5, B2 5/5). Em đã đối chiếu kết quả với yêu cầu ở mục 7. Điểm này là ước tính trong khi chờ test ẩn của coach.

Điều em học được nhiều nhất là cách kiểm tra một thay đổi trong prompt bằng kết quả trên từng ticket. Với T030, cả v1 và v2 đều nhận ra màn hình bị vỡ và gán mức `P1`. Khi đặt hai trace cạnh nhau, em thấy v1 trả `escalate=false`, còn v2 trả `true`, đúng với nhãn của ticket. Từ ví dụ đó, em hiểu con số tăng từ 12/20 lên 17/20 trên cả tập là số quyết định chuyển cấp đúng. [Trace T030 của v1](../../submission/evidence/cp4-trace-v1-t030.png) · [Trace T030 của v2](../../submission/evidence/cp4-trace-v2-t030.png)

## 10. Tài liệu tham khảo

- Em dùng hướng dẫn trong repo để thiết lập môi trường, chạy từng checkpoint và xác định bằng chứng cần lưu. [README](../../README.md) · [Hướng dẫn CP0–CP5](../../CHECKPOINTS.md)
- Em đối chiếu các kết quả ở mục 4–6 với ngưỡng trong chính sách gate và các quyết định được ghi khi phát hành. [Chính sách gate](../../release/policy.yaml) · [Nhật ký phát hành](../../release/audit_log.jsonl)
- Em dùng tiêu chí chấm điểm và danh sách tệp cần nộp để tự đánh giá và rà soát báo cáo. [Rubric](../../RUBRIC.md) · [Hướng dẫn nộp bài](../../SUBMISSION.md)
- Em dùng Codex để gợi ý cách trình bày khó khăn, bài học và điểm tự chấm ở mục 8–9 dựa trên bằng chứng của bài lab.
- Ở phần bonus, em dùng Codex để triển khai router và PSI, viết test canary, chạy eval trên tập cao điểm và tổng hợp kết quả vào mục 7.
- Công cụ AI đã dùng: ChatGPT/Codex hỗ trợ hoàn thiện TODO 2–7, kiểm thử offline và tổng hợp bằng chứng CP1. Với CP2, Codex hỗ trợ viết và kiểm tra digest, chạy baseline, đối chiếu đầu ra với nhãn gold và ghi số liệu vào báo cáo. Với CP3, Codex hỗ trợ cài eval gate, kiểm tra các trường hợp biên và tổng hợp kết quả hai ca thử. Với CP4–CP5, Codex hỗ trợ viết quyết định release, thiết kế prompt v2, chạy CI và diễn tập phát hành, rồi tổng hợp audit và trace.
