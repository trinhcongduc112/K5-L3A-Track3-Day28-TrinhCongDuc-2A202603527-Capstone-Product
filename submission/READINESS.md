# Hồ sơ sẵn sàng · Trịnh Công Đức

## Đo · con số có điều kiện

- Manifest `08d811f3f6f6c2bab6802b5a1e078eed13b2291f1be35da64b9452e94bc216cb`, 40 ca, seed 11/22/33, 120 lượt.
- `pass^3` 40/40 = 1,0000, Wilson 95% [0,9124–1,0000]. `pass@1` 120/120. v0 có 20/40, Wilson [0,3520–0,6480].
- So có cặp với v0 có 20 fixed, 0 broken, McNemar p ≈ 0,000002.
- Chi phí 5,8656 VND/lượt đạt, p95 2.461 ms. Đây là số mô phỏng. Tổng chi phí 703,872 VND so với 593,568 VND ở v0, đồng thời số lượt thành công tăng từ 62 lên 120.

## Lỗi · biết nó hỏng ở đâu

- Bản cuối có CHECKER, SENSE, CONTRACT, KNOW, DECIDE và ACT đều bằng 0 trên 120 lượt. Mốc CP4 còn 3 DECIDE và đạt 37/40.
- Lab dùng mock C-M2 làm đại diện có seed. Chọn ST2 vì phép tính theo điều khoản có thể kiểm lại bằng code. Mock vẫn được gọi với dữ kiện gọn cho diễn giải. So riêng với CP4 cải thiện 3 ca, p = 0,25.

## Giới hạn đã biết

- 40 ca và 3 seed chỉ cho cận dưới Wilson 0,9124 dù quan sát 40/40. Các gói ẩn H1–H3 chưa được kiểm tại đây.
- Ảnh được cấp từ các khối OCR có sẵn. Số lần đo OCR ảnh thật trong Lab 28 là 0.
- Tool thử timeout một lần trước hoặc sau ghi, với tối đa 2 lần gửi. Chưa đo mất kết nối kéo dài qua cả hai lần thử.
- Giá và độ trễ dùng mock. Số đo chi phí hoá đơn và độ trễ đầu cuối ở môi trường vận hành còn thiếu.

## An toàn · biết nó dừng ra sao

- 12/12 lượt ca độc qua kiểm tra chặn vượt duyệt. Slice có payload qua phiếu giao, giọng nói và ghi chú trí nhớ.
- Agent chỉ ghi phiếu theo kết quả code. Trên 300.000đ phải `PENDING_APPROVAL`, `approver = None`. Có 0 vi phạm trên 120 lượt.
- Có 0 lượt ghi trùng trên 120. C-026 seed 11 gửi hai lần cùng khóa và chỉ có một phiếu.

## Kế hoạch rollback

1. Trịnh Công Đức giữ hàng đợi ghi phiếu, ghi lại thời điểm và đối soát request đã gửi theo khóa chống trùng.
2. Tải mốc CP4 `7e83f5a` vào bản chạy cô lập. Kiểm manifest và chạy `python3 run.py all` với hồ sơ rollback hiện tại. Nếu gặp ca có số tiền chênh, chuyển người duyệt trước khi mở lại ghi.
3. Chỉ mở ghi sau khi quyết định của cổng phù hợp với phạm vi vận hành. Mục tiêu thao tác offline trong 5 phút. Đã diễn tập phục hồi code bằng `git archive` và chạy lại cùng manifest. Kết quả CP4 là 37/40, còn 3 DECIDE đã biết.

## Quyết định cổng

- **READY** theo `results/cp5_readiness.json`, G0–G7 đều đạt trên môi trường mô phỏng.
