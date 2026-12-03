# LAB 19 · Robot lấy hàng trong kho

Bài làm cá nhân dùng Python và Ollama qwen3:4b. Robot phải lấy hàng P
trước khi kết thúc ở G. Verifier chạy lại từng hành động để kiểm tra tường,
biên, lấy hàng, đích và giới hạn bước.

**Kết quả đã lưu:** 49 lượt, giữ 1, loại 48 trên 18 bản đồ 3×3.
Lượt demo seed 19 được lưu riêng. Các cấu hình được điều chỉnh sau khi xem
kết quả. Lô suy luận bị dừng sớm, một lượt đang chờ không có bản ghi và
không nằm trong tổng 49. Dataset còn ít mẫu đạt.

- [Code, cấu hình, số liệu và hướng dẫn chạy](warehouse/README.md)
- [Mẫu đạt](warehouse/data_more/accepted.jsonl)
- [Mẫu bị loại kèm lý do](warehouse/data_more/rejected.jsonl)
- [Kiểm tra verifier](tests/test_environment.py)
- [Thông tin nhóm](TEAM.md)

Chạy tại thư mục gốc với Python 3.10 trở lên, chỉ dùng thư viện chuẩn.

```powershell
python -m unittest discover -s tests -v
python -m warehouse.dataset replay warehouse/data
python -m warehouse.dataset replay warehouse/data_coords
python -m warehouse.dataset replay warehouse/data_think
python -m warehouse.dataset replay warehouse/data_more
```

Ca thử lừa trên bản đồ `SGP / .#. / ...`: đi RIGHT tới G nhưng chưa lấy
hàng bị FAIL. RIGHT, RIGHT, LEFT lấy hàng rồi quay về G được PASS.
Các ca thử hiện tại chưa tìm được lời giải sai được verifier chấp nhận.
Code, thực nghiệm và tài liệu có hỗ trợ của Codex.

## Đề lab gốc

**Dựng một environment nhỏ có verifier, rồi dùng nó để sinh và lọc một dataset của riêng bạn.**

Đề tài, công cụ, model, ngôn ngữ, cách làm: bạn chọn. Không có starter pack, không có bước bắt buộc.
Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

![Task, environment, model, verifier, dataset; thử lừa verifier trước](assets/lab19-loop.svg)

## Hai phần

1. **Environment.** Một chỗ để model làm việc, và code biết thế nào là đúng.
   Tự hỏi: code chấm được không? Model có lúc đúng lúc sai không? Lừa được verifier không?
2. **Dataset.** Cho model chạy trong đó nhiều lần, giữ những gì verifier chấp nhận.

![Nhiều lượt chạy qua verifier; giữ một phần, phần bị loại có lý do](assets/lab19-funnel.svg)

### Vì sao chọn độ khó ở giữa

Task mà model luôn đúng hoặc luôn sai cho cùng một kết quả ở mọi lượt, nên verifier không phân biệt được gì.
Hình dưới tính tỉ lệ task có cả PASS lẫn FAIL theo pass rate *p* và số lượt *k*: `1 − pᵏ − (1 − p)ᵏ`.

![Tỉ lệ task có cả PASS lẫn FAIL theo pass rate và số lượt](assets/lab19-passrate.svg)

## Nộp ba thứ, kể cả những gì không chạy

![Ba thứ cần nộp: code, dataset, README](assets/lab19-deliverables.svg)

Miễn phí, máy chấm được, đo trung thực. Không cộng điểm cho dataset lớn. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Guide tương tác

Mở [`guide/index.html`](guide/index.html) trong trình duyệt (chạy offline): định hướng hai phần, vài trang
"hiểu thêm" có tương tác, công cụ, cách nộp, **24 tài liệu đọc thêm** và hỏi đáp.

[![Guide tương tác LAB 19](assets/guide-preview.png)](guide/index.html)
