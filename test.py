#!/usr/bin/python3

import time

fb = open('/dev/fb0', 'wb', buffering=0)

# 測試 1: 全黑
fb.seek(0)
fb.write(b'\x00' * 1024)
time.sleep(1)

# 測試 2: 全白
fb.seek(0)
fb.write(b'\xff' * 1024)
time.sleep(1)

# 測試 3: 橫條紋
fb.seek(0)
fb.write((b'\xaa\x55' * 64) * 8)
time.sleep(1)

# 測試 4: 畫框（外框）
data = bytearray(1024)
# 頂部和底部行
for i in range(128):
    data[i] = 0xff        # 頂部
    data[896 + i] = 0xff  # 底部
# 左右邊
for page in range(8):
    data[page * 128] = 0xff      # 左邊
    data[page * 128 + 127] = 0xff  # 右邊
fb.seek(0)
fb.write(data)

fb.close()

