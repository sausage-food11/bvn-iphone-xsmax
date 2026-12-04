# Bleach vs Naruto (3.7) — Dự án Build IPA Offline cho iPhone XS Max

Bộ dự án tự động hóa (Vibe-Code Ready) dựa trên mã nguồn mở chính thức [`5DPLAY-Game-Studio/BleachVsNaruto`](https://github.com/5DPLAY-Game-Studio/BleachVsNaruto) (GPL-3.0), được tinh chỉnh chuyên biệt cho **iPhone XS Max (2688 × 1242 px @3x Super Retina OLED)**:

- **Giữ nguyên 100% gameplay & tài nguyên gốc** của 5DPLAY (`CORE_KernelLogic` + `SHELL_Mob` + `TagAssets`).
- **Chơi 100% Offline**, tự động lưu và sao lưu file save (`bvnsave.sav`) vào ứng dụng **Tệp (Files)** trên iPhone để không bao giờ mất tiến trình khi gia hạn 7 ngày.
- **Điều khiển cảm ứng ảo đầy đủ trên màn hình**: D-Pad 4 hướng + trượt chéo, Đánh thường (`J`), Nhảy (`K`), Tốc biến (`L`), Kỹ năng (`U`), Tuyệt kỹ 100 Nộ (`I`), Hỗ trợ / Bộc khí (`O`), Vạn Giải / Biến hình 300 Nộ (`JK`), Tạm dừng, cùng trình kéo-thả chỉnh vị trí & kích thước nút trực tiếp trong `OPTION -> JOY SET -> CUSTOM`.
- **Tối ưu Safe Area cho iPhone XS Max**: Dịch toàn bộ nút ảo khỏi vùng **Tai thỏ (Notch 44pt)**, góc bo OLED và **thanh vuốt Home Indicator (21pt)**; bổ sung `LaunchScreen.storyboardc` để chạy đúng độ phân giải gốc `2688 × 1242` toàn màn hình; sửa lỗi gốc nút `Cancel` (`0×0 px`) ở màn hình chọn tướng trên iOS.
- **Bảo mật tuyệt đối**: Không chứa và không bao giờ yêu cầu Apple ID, mật khẩu hay khóa cá nhân của bạn trên GitHub. Bạn tự ký file `.ipa` ngay trên máy cá nhân bằng **Sideloadly** hoặc **SideStore** với Apple ID miễn phí.

## Cách chạy nhanh (3 bước không cần biết code)
1. Tạo 1 kho (Repository) mới trên GitHub và kéo-thả toàn bộ các thư mục trong gói này lên.
2. *(Khuyên dùng để có đủ 100% giao diện gốc)*: Bỏ gói `flashsrc_ui.zip` (chứa `ui/*.swf` + `effect.swf`, xem hướng dẫn trong `prebuilt/README_BO_FILE_VAO_DAY.md`) vào thư mục `prebuilt/`.
3. Vào tab **Actions** -> chọn **Build Bleach vs Naruto iOS IPA (iPhone XS Max)** -> bấm **Run workflow** -> Tải file `BleachVsNaruto-iPhoneXSMax.ipa` về và ký cài vào iPhone XS Max bằng **Sideloadly** / **SideStore**!
