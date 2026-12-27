# Tạo biểu tượng màn hình chính riêng cho từng giao diện: đổi màu nền đỏ của icon gốc sang màu chủ đạo của giao diện.
# Dùng: python3 tools/tao-icon.py icons/icon-512.png icons
import sys
from PIL import Image
from collections import deque
src, outdir = sys.argv[1], sys.argv[2]
base = Image.open(src).convert('RGB'); W, H = base.size; px = base.load()
def bgish(p): r, g, b = p; return g < 90 and b < 100 and r > g + 40
mask = [[False]*H for _ in range(W)]; q = deque([(0,0),(W-1,0),(0,H-1),(W-1,H-1)])
for x, y in q: mask[x][y] = True
while q:
    x, y = q.popleft()
    for nx, ny in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
        if 0 <= nx < W and 0 <= ny < H and not mask[nx][ny] and bgish(px[nx, ny]):
            mask[nx][ny] = True; q.append((nx, ny))
THEMES = {  # màu nền (sáng nhất ở giữa trên)
  'neon': (150, 60, 255), 'hoangkim': (215, 170, 50), 'sacxuan': (255, 110, 165),
  'vip': (30, 140, 85), 'toigian': (80, 76, 70), 'sankhau': (240, 130, 25) }
REF = 215.0
for name, col in THEMES.items():
    im = base.copy(); o = im.load()
    for x in range(W):
        for y in range(H):
            if mask[x][y]:
                f = min(1.15, px[x, y][0] / REF)
                o[x, y] = tuple(min(255, int(c * f)) for c in col)
    # viền chống răng cưa: điểm giáp nền pha nhẹ
    for s in (512, 192, 180, 32):
        im.resize((s, s), Image.LANCZOS).save(f'{outdir}/{name}-{s}.png', optimize=True)
print('ok', list(THEMES))
