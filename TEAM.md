## Bài làm cá nhân
Code nằm trong `warehouse/environment.py`, `warehouse/pilot.py`,
`warehouse/dataset.py`. Kiểm tra nằm trong `tests/test_environment.py`.
Đã lưu 49 phản hồi model, giữ 1, loại 48. README gốc có lệnh kiểm tra lại.
Codex hỗ trợ viết code, chạy thực nghiệm và soạn tài liệu.
Phần cá nhân bên dưới ghi phạm vi bài làm và nội dung cần tìm hiểu thêm.


Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin

- Họ và tên: `VoThanhHuy`
- Lớp: `L3B`
- Nơi nộp: repository hiện tại.
- Task chọn: Robot lấy hàng trong kho.

- **Environment:** task, `reset` / action / `step`, chỗ model làm việc.
- **Verifier:** code trả PASS hoặc FAIL kèm lý do, và một ca đã thử lừa verifier (kết quả, và cách vá nếu lách được).
- **Dataset và README:** số lượt sinh, số giữ, vài mẫu bị loại kèm lý do, giới hạn còn thiếu.

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
|   1 | Võ Thanh Huy | 2A202603879 | Environment, verifier, dataset và README, có ChatGPT hỗ trợ |


## Cá nhân

## VoThanhHuy-2A202603879

### Phần việc phụ trách

Em làm bài cá nhân nên phụ trách cả hai phần của lab. Em chọn đề tài robot lấy hàng trong kho và dùng model `qwen3:4b` chạy qua Ollama trên máy.
Environment và verifier nằm trong `warehouse/environment.py`, phần gọi model trong `warehouse/pilot.py`, phần sinh và lọc trong `warehouse/dataset.py`.

### Đóng góp cụ thể

Em dùng ChatGPT hỗ trợ triển khai code và tổng hợp kết quả. Bài làm yêu cầu robot đi lấy hàng trước rồi mới tới cửa ra. Verifier
kiểm tra lại các bước model đưa ra, gồm có đi vào tường, ra ngoài bản đồ,
lấy được hàng và đến đúng đích hay chưa.

Một ca thử là cho robot đi thẳng đến cửa ra khi chưa lấy hàng. Verifier đã loại lời giải này. Kết quả thực nghiệm lưu được 49 phản hồi, giữ 1 và loại 48. Lỗi gặp nhiều nhất là đi vào tường hoặc ra ngoài bản đồ.

### Bằng chứng

- Mẫu đạt nằm trong `warehouse/data_more/accepted.jsonl`.
- Các mẫu bị loại và lý do nằm trong các file `rejected.jsonl` của từng lô.
- Các ca kiểm tra verifier nằm trong `tests/test_environment.py`.

Chạy `python -m warehouse.dataset replay warehouse/data_more` để chấm lại lô mở rộng, kết quả là 24 lượt, giữ 1 và loại 23. README gốc có đủ lệnh chấm lại cả bốn lô. Dataset hiện còn ít mẫu đạt, phần suy luận của model đã dừng sớm sau khi phản hồi đầu tiên hết giới hạn token và trả chuỗi rỗng.
