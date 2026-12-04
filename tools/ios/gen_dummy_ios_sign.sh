#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# Tạo chứng chỉ tự ký tạm thời (.p12 chuẩn 3DES/SHA1 tương thích Java adt.jar)
# và hồ sơ .mobileprovision giả lập chuẩn CMS/PKCS#7 ngay trên máy ảo CI.
# TUYỆT ĐỐI KHÔNG CẦN APPLE ID, MẬT KHẨU HAY KHÓA CÁ NHÂN CỦA NGƯỜI DÙNG!
# Khi tải file .ipa về máy tính, Sideloadly / SideStore / AltStore sẽ tự động
# gỡ chữ ký tạm này và ký lại bằng Apple ID miễn phí của riêng bạn.
# ==============================================================================

OUT_DIR="${1:-/tmp/bvn_dummy_sign}"
APP_ID="${2:-net.play5d.game.bvn.ios.xsmax}"
STOREPASS="123456"

mkdir -p "$OUT_DIR"
cd "$OUT_DIR"

openssl req -x509 -newkey rsa:2048 \
  -keyout dummy.key \
  -out dummy.crt \
  -days 365 -nodes \
  -subj "/CN=Apple Development: BVN Local CI (DUMMYTEAM1)/OU=DUMMYTEAM1/O=BVN Offline CI/C=US"

openssl x509 -in dummy.crt -outform DER -out dummy.cer

# Dùng thuật toán PBE-SHA1-3DES (-legacy nếu OpenSSL 3) để Java KeyStore trong Harman ADT đọc được 100%
if openssl pkcs12 -help 2>&1 | grep -q -- "-legacy"; then
  openssl pkcs12 -export -legacy \
    -certpbe PBE-SHA1-3DES -keypbe PBE-SHA1-3DES -macalg sha1 \
    -out dummy.p12 -inkey dummy.key -in dummy.crt -password "pass:${STOREPASS}"
else
  openssl pkcs12 -export \
    -out dummy.p12 -inkey dummy.key -in dummy.crt -password "pass:${STOREPASS}"
fi

CERT_B64=$(base64 < dummy.cer | tr -d '\n\r ')

cat > profile.plist <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>AppIDName</key>
    <string>BVN iOS XS Max CI</string>
    <key>ApplicationIdentifierPrefix</key>
    <array>
        <string>DUMMYTEAM1</string>
    </array>
    <key>CreationDate</key>
    <date>2026-01-01T00:00:00Z</date>
    <key>Platform</key>
    <array>
        <string>iOS</string>
    </array>
    <key>DeveloperCertificates</key>
    <array>
        <data>${CERT_B64}</data>
    </array>
    <key>Entitlements</key>
    <dict>
        <key>application-identifier</key>
        <string>DUMMYTEAM1.${APP_ID}</string>
        <key>com.apple.developer.team-identifier</key>
        <string>DUMMYTEAM1</string>
        <key>get-task-allow</key>
        <true/>
    </dict>
    <key>ExpirationDate</key>
    <date>2028-12-31T23:59:59Z</date>
    <key>Name</key>
    <string>BVN Ephemeral CI Profile</string>
    <key>ProvisionedDevices</key>
    <array>
        <string>00008020-0011223344556677</string>
    </array>
    <key>TeamIdentifier</key>
    <array>
        <string>DUMMYTEAM1</string>
    </array>
    <key>TeamName</key>
    <string>BVN Offline CI</string>
    <key>TimeToLive</key>
    <integer>365</integer>
    <key>UUID</key>
    <string>11111111-2222-3333-4444-555555555555</string>
    <key>Version</key>
    <integer>1</integer>
</dict>
</plist>
EOF

openssl smime -sign \
  -in profile.plist \
  -out dummy.mobileprovision \
  -outform DER \
  -signer dummy.crt \
  -inkey dummy.key \
  -nodetach

echo "[gen_dummy_ios_sign] Đã tạo xong dummy.p12 và dummy.mobileprovision tại: $OUT_DIR"
