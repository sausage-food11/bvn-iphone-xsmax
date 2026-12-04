# Thư mục `prebuilt/` — Nơi bỏ gói giao diện gốc (FlashSrc SWF)

Kho mã nguồn của **5DPLAY-Game-Studio** chia tài nguyên làm 2 phần:
1. **`BleachVsNaruto_TagAssets`** (994 file nhân vật, map, nhạc, nút ảo, `mob_ui.swf`) -> **GitHub Actions đã tự động tải 100% cho bạn!**
2. **`BleachVsNaruto_FlashSrc`** (12 file giao diện `ui/*.swf` + `effect.swf` ở định dạng gốc `.xfl` của Adobe Animate).

Vì máy chủ GitHub Actions không được phép cài phần mềm thương mại **Adobe Animate**, bạn có **2 cách cực dễ** để có trọn vẹn 100% giao diện gốc:

### Cách 1 (Nhanh nhất — Không cần cài Adobe Animate):
- Tải bản cài Android chính thức **Bleach vs Naruto 3.7 (`.apk`)** hoặc bản Windows (`.zip`) từ kênh chính thức của 5DPLAY (`https://bvn-sports.com/`).
- Nếu file dưới **25 MB** (hoặc chia nhỏ `.zip` chỉ lấy thư mục `assets/ui/` và file `assets/effect.swf` — tổng dung lượng chỉ khoảng **8–15 MB**!):
  1. Trên máy tính, đổi đuôi file `.apk` thành `.zip` rồi giải nén.
  2. Vào thư mục `assets/`, nén riêng thư mục `ui/`, `font/` và file `effect.swf` thành 1 file nhỏ tên `flashsrc_ui.zip` (~12 MB).
  3. Kéo thả file `flashsrc_ui.zip` vào đúng thư mục `prebuilt/` này trên GitHub!
- Script `tools/ios/prepare_flashsrc_assets.py` sẽ tự động nhận diện, bung đúng chỗ và build ra file `.ipa` giữ nguyên 100% giao diện & hiệu ứng gốc!

### Cách 2 (Dành cho máy Windows có cài Adobe Animate 2021+):
- Chạy `tools\script\publish.bat` trên bản clone của repo, sau đó nén `shared/lib/swc/` + `shared/assets/assets/ui/` + `shared/assets/assets/effect.swf` + `shared/assets/assets/font/` thành `flashsrc_ui.zip` và bỏ vào thư mục `prebuilt/` này.
