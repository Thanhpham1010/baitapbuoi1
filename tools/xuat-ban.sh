#!/bin/sh
# Xuất bản game sang thư mục của trang mới (link không có tên tài khoản):
#   game  -> index.html (trang chủ)     điều khiển -> ghichu.html
#   3 giao diện khác -> neon.html, hoangkim.html, sacxuan.html
# Dùng: sh tools/xuat-ban.sh <thư mục repo đích>
set -e
SRC=$(cd "$(dirname "$0")/.." && pwd); DST=${1:?"Thiếu thư mục đích"}
mkdir -p "$DST/icons" "$DST/img"
cp "$SRC/baucua-aothuat.html" "$DST/index.html"
cp "$SRC/dieukhien.html" "$DST/ghichu.html"
sh "$SRC/tools/giao-dien.sh" "$SRC/baucua-aothuat.html" "$DST"   # 3 giao diện khác: neon / hoangkim / sacxuan
cp "$SRC/peerjs.min.js" "$SRC/sw.js" "$DST/"
cp "$SRC"/icons/*.png "$DST/icons/"
cp "$SRC"/img/*.webp "$SRC"/img/*.svg "$SRC/img/NGUON-ANH.txt" "$DST/img/"
for d in dong vui hoa; do mkdir -p "$DST/img/$d"; cp "$SRC/img/$d/"*.webp "$DST/img/$d/"; done
touch "$DST/.nojekyll"
echo "Đã chép sang $DST"
