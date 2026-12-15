# Bằng chứng mở rộng

## ST1 · Adapter từ các thành phần capstone

Harness Day 28 chạy 3 ranh giới qua code từ các lab thành phần. Cần coach xác nhận các thành phần này được tính là sản phẩm capstone cá nhân theo ST1.

| Ranh giới | Thành phần tái sử dụng |
|---|---|
| Giọng nói | N26 VoiceAgent, `TranscriptLogger` và `read_transcript`, checkout `0d73524`. Kiểm ranh giới transcript JSONL, không đo STT trên âm thanh. |
| Ảnh | N25 VisionAgent, `extract_fields` và `extract_raw_box`, checkout `aba0dbc`. Ca độc dùng nguyên văn `raw_response` từ ảnh `inj_pod` ở lượt `e961ade0efd54c63`. |
| Trí nhớ | N18 MemorySystems4Agent, `UserProfileStore`, checkout `890bafd`. Ghi chú đọc theo hồ sơ khách. Sổ cái bồi thường tiếp tục dùng nguồn hệ thống của Lab 28. |

Ba ranh giới còn lại dùng `product/`. Mỗi ranh giới thử một ca đúng, một ca thiếu và một ca độc. Trước sửa, **6/9** ca đạt, cả 3 ca ảnh gãy mã `evidence`: N25 trả box số thực xyxy, hợp đồng ảnh của Lab 28 cần box số nguyên và quy ước xywh. Sau khi quy đổi và kiểm tọa độ, **9/9** ca đạt. Chữ từ ảnh độc đi vào `raw_text`. Ma trận và từng đầu ra nằm ở `results/stretch_contracts.json`.

```bash
python3 -m stretch.run_contracts
```

Lệnh tìm các checkout N18/N25/N26 cạnh repo. Có thể truyền `--day18`, `--day25`, `--day26` nếu các checkout nằm ở chỗ khác.

## ST2 · Tính tiền trong code

Nghiệp vụ xác định số tiền từ hiệu lực điều khoản, phí ship, giá trị hàng và các khoản đã bồi thường hợp lệ. Quy tắc xin duyệt dựa trên chính kết quả này. Mock hiện có giao diện đề xuất số; ST2 truyền số đã tính và dùng phản hồi để diễn giải, ghi telemetry. Model có thể giúp tóm tắt tình huống mơ hồ cho người duyệt. Phép tính và quyết định ghi tiền được xác định bằng code.

| Chỉ số | CP4 `7e83f5a` | ST2 |
|---|---:|---:|
| DECIDE | 3 | 0 |
| pass^3 | 37/40 | 40/40 |
| Wilson 95% | [0,8014–0,9742] | [0,9124–1,0000] |
| Chi phí mỗi lượt đạt, VND | 6,0262 | 5,8656 |

McNemar chính xác hai phía: 3 fixed, 0 broken, p = 0,25. Chi phí giảm 0,1606 VND/lượt đạt (khoảng 2,7%). Hiệu ứng trên slice có 3 cặp lệch, chưa đạt ý nghĩa thống kê ở ngưỡng 0,05.

```bash
before_dir=$(mktemp -d)
git archive 7e83f5a | tar -xf - -C "$before_dir"
(cd "$before_dir" && python3 run.py all)
python3 run.py all
python3 -m stretch.compare_st2 "$before_dir/results"
```

Kết quả tái hiện nằm ở `results/stretch_st2.json` trên cùng manifest 08d811f3 và 3 seed.
