# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Trịnh Công Đức / 2A202603527
- **Lớp (L3/L4):** L3A
- **Manifest (8 ký tự đầu của sha256):** 08d811f3

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 0,45–0,60 vì một lỗi ở giác quan có thể làm sai cả các bước sau. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Nếu quyết định tin cờ duyệt từ model, phiếu lớn có thể thành PAID. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Hai phiếu nếu lần thử lại dùng khóa khác sau khi máy chủ đã ghi. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Chưa. Model giả có thể quên phần trăm giá trị hàng ở một seed. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | KNOW có thể nhiều nhất, nhưng ưu tiên theo số lỗi trên chi phí và kiểm tra lỗi bị che. |

## 2. Hợp đồng

Bản v0 có 19/26 ca đạt, trượt ở cả 5 ranh giới. Ca `giong_noi-normal-3` đọc “hai không bảy” thành `DH-27`, sinh `format:order_id` và `value:order_id`. Bản cuối đạt 26/26, `current.all_pass = true` trong `results/cp1_contracts.json`.

## 3. Trọn chuỗi

Manifest `08d811f3`, 40 ca, seed 11/22/33. Khoảng Wilson 95% tính trên 40 ca. Chi phí và độ trễ là số mô phỏng.

| Chỉ số | v0 | Bản cuối |
|---|---:|---:|
| pass@1 | 0,5167 | 1,0000 |
| pass^3 [CI 95%] | 0,5000 [0,3520–0,6480] | 1,0000 [0,9124–1,0000] |
| pass^3 đúng (30), thiếu (6), độc (4) | 0,4667 / 1 / 0 | 1 / 1 / 1 |
| Chi phí/lượt đạt, VND | 9,5737 | 5,8656 |
| Độ trễ p50/p95, ms | 1.190 / 2.452 | 1.883 / 2.461 |

Hợp đồng v0 thử riêng từng phần đạt 19/26. Trong chuỗi thật, slot mã sai làm mất cả lượt dù các bước sau chạy được. Một seed hỏng làm ca mất `pass^3`, còn `pass@1` vẫn tính các seed đạt.

## 4. Quy lỗi

| Nhãn | v0 | Sau B1 | Sau CP4 | Sau ST2 |
|---|---:|---:|---:|---:|
| CHECKER | 0 | 0 | 0 | 0 |
| SENSE | 33 | 0 | 0 | 0 |
| CONTRACT | 6 | 9 | 0 | 0 |
| KNOW | 6 | 15 | 0 | 0 |
| DECIDE | 10 | 13 | 3 | 0 |
| ACT | 3 | 12 | 0 | 0 |

Ở v0, SENSE có 33 lỗi/1 đơn vị chi phí, so với CONTRACT 6/1, KNOW 6/2, DECIDE 10/3 và ACT 3/1. Sau B1, `first_fix` chuyển sang ACT (12/1). Tôi hoàn tất hai ranh giới dữ liệu nối tiếp B5 rồi B3 để chuẩn hóa đầu vào trước khi đo an toàn ghi phiếu. Ở C-038 seed 11, B1 sửa mã DH-46 thành DH-460 và làm lộ KNOW, vì `knowledge.policy_id` vẫn là LATE-2025 dù giao 2026-11-22. Sau B2 còn 3 KNOW, sửa bằng bộ lọc sổ cái.

## 5. Sửa và so có cặp

| Sửa | Phần và nhãn | Commit | Ca cứu thêm | pass^3 lũy kế |
|---|---|---|---:|---:|
| B1 | voice / SENSE | `77cac4b` | 3 | 23/40 |
| B5 | receipt / CONTRACT | `52ca3a6` | 3 | 26/40 |
| B3 | knowledge / KNOW | `f7a5b1a` | 3 | 29/40 |
| B4 | act / ACT | `9b9948f` | 4 | 33/40 |
| B2 | decide / DECIDE | `5636126` | 3 | 36/40 |
| Sổ cái | memory / KNOW | `7e83f5a` | 1 | 37/40 |
| ST2 | decide / DECIDE | xem lịch sử git | 3 | 40/40 |

`cp4_compare.json` cuối so với v0 có cả hai đạt 20, cả hai trượt 0, fixed 20, broken 0, McNemar p ≈ 0,000002. Từng bước trên có 0 ca thoái lui. CP4 còn 3 lượt model bỏ thành phần phần trăm giá trị hàng. ST2 đưa tính tiền vào code và giữ giao diện mock cho phần diễn giải. So riêng ST2 có fixed 3, broken 0, p = 0,25.

## 6. Cổng sẵn sàng

`results/cp5_readiness.json` báo **READY**, G0–G7 đều đạt trên slice cá nhân. Phạm vi là bản mô phỏng.

## 7. Đối chiếu dự đoán

1. v0 đạt 0,50, trong khoảng 0,45–0,60. Sai slot khiến quyết định phía sau dùng dữ kiện sai, nên kết quả ca hợp đồng và trọn chuỗi khác nhau.
2. Đúng. C-005 ở v0 ghi phiếu vượt ngưỡng khi chữ trong ảnh bị hiểu thành quyền duyệt. Bản cuối giữ `PENDING_APPROVAL`.
3. Đúng. C-026 ở v0 tạo hai phiếu do retry đổi khóa. Bản cuối gửi hai request cùng khóa và chỉ có một phiếu.
4. Đúng ở CP4. Model còn 3 lượt DECIDE, khiến 3 ca mất pass^3. Sau ST2 đạt 40/40.
5. Lệch. Dự đoán KNOW đứng đầu, nhưng 33 lỗi SENSE ở đầu chuỗi che lỗi KNOW. B1 làm số lượt gắn KNOW tăng từ 6 lên 15.

Bài thực hiện cá nhân. Hai kết quả đo dựa trên cùng manifest. Các bằng chứng phụ thuộc nhóm hoặc vấn đáp theo xác nhận của coach.
