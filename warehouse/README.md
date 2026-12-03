# Robot lấy hàng trong kho

## Bài toán

Model điều khiển robot trên bản đồ lưới. Robot bắt đầu tại `S`, phải
đi qua ô lấy hàng `P`, rồi kết thúc tại cửa ra `G` trong giới hạn bước.
Mục tiêu của dataset là các kế hoạch di chuyển tuân thủ ràng buộc lấy hàng.

| Ký hiệu | Ý nghĩa |
| --- | --- |
| `S` | Vị trí bắt đầu |
| `P` | Hàng cần lấy, tự động lấy khi bước vào |
| `G` | Cửa ra |
| `#` | Vật cản |
| `.` | Ô trống |

Hành động chỉ gồm `UP`, `DOWN`, `LEFT`, `RIGHT`, mỗi bước đi một ô.
Không đi chéo, không xuyên vật cản, không ra ngoài bản đồ.
Được đi qua `G` khi chưa lấy hàng, nhưng chưa hoàn thành nhiệm vụ.
Hoàn thành ngay khi đến `G` sau khi lấy hàng; hành động thừa sau đó bị loại.
Không bắt buộc đường đi ngắn nhất. Chỉ chấp nhận danh sách hành động đầy đủ
và hợp lệ, có độ dài không vượt `max_steps`.

Model trả về JSON theo định dạng sau.

```json
{"actions": ["RIGHT", "DOWN", "LEFT"]}
```

Ví dụ định dạng trên không phải lời giải cho một bản đồ cụ thể.
Hàm `grade` đọc JSON và chuyển danh sách hành động cho verifier.

## Environment và verifier

- `reset(seed, size=5, wall_rate=0.18)`: sinh task có lời giải và state mới.
  Cùng seed và cấu hình cho cùng task. Thử tối đa 1.000 bản đồ.
- `Warehouse.step(action)`: cập nhật vị trí, trạng thái lấy hàng và số bước.
  Hành động không hợp lệ không đổi state, và khiến verifier loại lời giải.
- `solve(task)`: BFS trên trạng thái `(hàng, cột, đã lấy hàng)`.
  Đây là lời giải tham chiếu để kiểm tra task, không phải output model.
- `verify(task, actions)`: tạo state mới, chạy lại mọi hành động, trả
  `pass` và `reason`. Không tin lời khai thành công của model.

Giới hạn bước của task sinh tự động là `max(8, 2 × số bước BFS)`.
Seed và bản đồ đều phải được lưu khi xuất dataset ở phần sau.

## Chạy phần 1

Tại thư mục gốc của repository, dùng Python và thư viện chuẩn:

```powershell
python -m warehouse.environment --seed 19
python -m unittest discover -s tests -v
```

Lệnh đầu in task, đường đi BFS và kết quả verifier. Kết quả này chỉ là demo
của lời giải tham chiếu, không được tính thành dataset sinh bởi model.

Các kiểm tra gồm: đến cửa ra khi chưa lấy hàng, lấy hàng nhưng chưa đến đích,
xuyên tường, ra ngoài, giả mạo thành công, sai kiểu hành động, vượt giới hạn
và hành động thừa sau khi hoàn thành. Ngoài ra kiểm tra sinh lặp lại và
chạy lại lời giải tham chiếu trên 100 seed. Số seed này không phải số mẫu model.

## Tình trạng và giới hạn

Đã có environment, BFS và verifier cho một món hàng trên bản đồ tĩnh.
Dataset nhiều lượt bao phủ 18 bản đồ 3×3. Số mẫu đạt còn ít.
Environment hiện chỉ hỗ trợ một món hàng và vật cản tĩnh.

## Phần 2 · Chạy thử Ollama

Chạy `python -m warehouse.pilot --seed 19 --model-seed 1` từ thư mục gốc.
Model nhận luật và bản đồ. Python đọc trường `actions` trong JSON trả về
và chạy lại các bước. Thêm `--output ten-file-moi.json` để lưu một lượt mới.

[Lượt đã chạy](pilot_seed19.json) ghi lại prompt, cấu hình và câu trả lời gốc.
Model trả chín bước. Bước đầu `UP` hợp lệ, bước hai `LEFT` đụng tường.
Verifier trả FAIL với `action_index = 1` (đếm từ 0). Đây là một mẫu bị loại.

## Phần 3 · Sinh và lọc dataset

Hai lô đầu dùng cùng sáu bản đồ (seed 0–5), hai lượt mỗi bản đồ
(model seed 1–2), temperature 0.6. Lượt thử seed 19 ở trên được lưu riêng.
Mỗi dòng trong `raw.jsonl` chứa bản đồ, request gửi đến Ollama, câu trả lời
gốc và kết quả chấm. `accepted.jsonl` giữ các lượt PASS, `rejected.jsonl`
giữ các lượt FAIL cùng lý do. Đơn vị đếm là lượt sinh, kể cả khi hai lượt
cho cùng một đáp án.

Chấm lại dữ liệu đã lưu bằng Python, kể cả khi Ollama đang tắt.

```powershell
python -m warehouse.dataset replay warehouse/data
python -m warehouse.dataset replay warehouse/data_coords
python -m warehouse.dataset replay warehouse/data_think
python -m warehouse.dataset replay warehouse/data_more
```

Để sinh lại, dùng `generate` thay cho `replay` và chọn thư mục mới.
Với cấu hình thứ hai thêm `--coordinates`. Với cấu hình thứ ba thêm
`--coordinates --think`. Prompt có tọa độ ghi vị trí của S, P, G và
quy ước hàng/cột. Chế độ suy luận cũng tăng giới hạn token từ 256 lên 2048.
Lô suy luận dừng sớm sau khi lượt hoàn tất đầu tiên hết token và trả chuỗi rỗng.
Lô mở rộng dùng `--coordinates --start 6 --count 12`.

| Lô (thư mục) | Lượt ghi được | Giữ | Loại |
| --- | ---: | ---: | ---: |
| Bản đồ ký tự (`data`) | 12 | 0 | 12 |
| Thêm tọa độ (`data_coords`) | 12 | 0 | 12 |
| Thêm tọa độ, bật suy luận (`data_think`) | 1 | 0 | 1 |
| Thêm tọa độ, seed bản đồ 6–17 (`data_more`) | 24 | 1 | 23 |
| **Tổng** | **49** | **1** | **48** |

[Mẫu đạt](data_more/accepted.jsonl) đến từ bản đồ seed 7, model seed 2.
Cùng bản đồ, model seed 1 có bước đụng tường hoặc ra ngoài biên.
Trong 48 lượt bị loại, 33 lượt vi phạm tường/biên, 8 lượt có hàng nhưng
chưa đến đích, 5 lượt chưa lấy hàng, 1 lượt đi thêm sau khi giao hàng và
1 lượt trả chuỗi rỗng. Các cấu hình được chọn dần sau khi xem kết quả từng lô.

Code và tài liệu phần này được tạo với sự hỗ trợ của Codex.
Thông tin thành viên và phần đóng góp cá nhân trong `TEAM.md` cần được
người học hoàn thiện theo việc thực sự làm và hiểu.
