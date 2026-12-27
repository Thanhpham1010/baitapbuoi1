#!/bin/sh
# Tạo 6 bản giao diện khác của game (cùng chức năng, khác màu sắc, hình dạng và bố cục):
#   neon.html (Đêm Neon) · hoangkim.html (Hoàng Kim) · sacxuan.html (Sắc Xuân)
#   vip.html (Bàn Sòng VIP) · toigian.html (Tối Giản Sang Trọng) · sankhau.html (Sân Khấu Ánh Đèn)
# Mỗi bản = baucua-aothuat.html + data-theme trên thẻ <html> + biểu tượng màu riêng (icons/<tên>-*.png, tạo bằng tools/tao-icon.py)
# + tên riêng khi lưu ra màn hình chính.
# Dùng: sh tools/giao-dien.sh <tệp game nguồn> <thư mục đích>
set -e
SRC=${1:?"Thiếu tệp game nguồn"}; DST=${2:?"Thiếu thư mục đích"}
for pair in "neon:Bầu Cua Neon" "hoangkim:Hoàng Kim" "sacxuan:Sắc Xuân" "vip:Sòng VIP" "toigian:Tối Giản" "sankhau:Sân Khấu"; do
  t=${pair%%:*}; name=${pair#*:}
  sed -e 's/^<html lang="vi">$/<html lang="vi" data-theme="'"$t"'">/' \
      -e 's#icons/icon-\([0-9]*\)\.png#icons/'"$t"'-\1.png#g' \
      -e 's#<meta name="apple-mobile-web-app-title" content="Bầu Cua">#<meta name="apple-mobile-web-app-title" content="'"$name"'">#' \
      -e 's#<title>Bầu Cua Tôm Cá</title>#<title>Bầu Cua Tôm Cá · '"$name"'</title>#' "$SRC" > "$DST/$t.html"
  grep -q "data-theme=\"$t\"" "$DST/$t.html" && grep -q "icons/$t-180.png" "$DST/$t.html" && grep -q "content=\"$name\"" "$DST/$t.html" \
    || { echo "Lỗi: không tạo được giao diện $t" >&2; exit 1; }
done
echo "Đã tạo 6 giao diện trong $DST"
