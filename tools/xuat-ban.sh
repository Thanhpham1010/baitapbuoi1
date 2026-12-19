#!/bin/sh
# Xuất bản game sang thư mục của trang mới (link không có tên tài khoản):
#   game  -> index.html (trang chủ)     điều khiển -> ghichu.html
# Dùng: sh tools/xuat-ban.sh <thư mục repo đích>
set -e
SRC=$(cd "$(dirname "$0")/.." && pwd); DST=${1:?"Thiếu thư mục đích"}
mkdir -p "$DST/icons" "$DST/img"
cp "$SRC/baucua-aothuat.html" "$DST/index.html"
cp "$SRC/dieukhien.html" "$DST/ghichu.html"
cp "$SRC/peerjs.min.js" "$SRC/sw.js" "$DST/"
cp "$SRC"/icons/*.png "$DST/icons/"
cp "$SRC"/img/*.webp "$SRC"/img/*.svg "$SRC/img/NGUON-ANH.txt" "$DST/img/"
touch "$DST/.nojekyll"
echo "Đã chép sang $DST"
