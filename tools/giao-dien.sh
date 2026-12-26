#!/bin/sh
# Tạo 3 bản giao diện khác của game (cùng chức năng, chỉ đổi màu sắc/kiểu dáng):
#   neon.html (Đêm Neon) · hoangkim.html (Hoàng Kim) · sacxuan.html (Sắc Xuân)
#   vip.html (Bàn Sòng VIP) · toigian.html (Tối Giản Sang Trọng) · sankhau.html (Sân Khấu Ánh Đèn) — khác cả bố cục
# Mỗi bản = baucua-aothuat.html + thuộc tính data-theme trên thẻ <html>.
# Dùng: sh tools/giao-dien.sh <tệp game nguồn> <thư mục đích>
set -e
SRC=${1:?"Thiếu tệp game nguồn"}; DST=${2:?"Thiếu thư mục đích"}
for t in neon hoangkim sacxuan vip toigian sankhau; do
  sed 's/^<html lang="vi">$/<html lang="vi" data-theme="'"$t"'">/' "$SRC" > "$DST/$t.html"
  grep -q "data-theme=\"$t\"" "$DST/$t.html" || { echo "Lỗi: không gắn được giao diện $t" >&2; exit 1; }
done
echo "Đã tạo 6 giao diện trong $DST"
