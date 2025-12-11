# OLED_sinowealth_SH1106

## SH1106 與 SSD1307 的重要差異
```
1. **欄地址偏移**：SH1106 內部 RAM 是 132x64，但顯示區域只有 128x64
   - 需要在欄地址設定時加上偏移量 +2（或 +4，視硬體而定）

2. **不支援水平定址模式**：SH1106 只支援頁面定址模式

3. **不支援電荷泵命令 0x8D**
```

## Device Tree 配置範例

```dts
&i2c3 {
	status = "okay";
	clock-frequency = <100000>;

	ssd1306@3c {
		compatible = "sinowealth,sh1106";
		reg = <0x3c>;

		solomon,width = <128>;
		solomon,height = <64>;
		solomon,page-offset = <0>;

		solomon,com-invdir;
	};
};
```


## SSD1307FB / SSD1306 / SH1106 Linux Framebuffer Driver

本驅動是 Linux framebuffer 裝置的擴充版本，基於原始
`ssd1307fb.c`，新增對 **SH1106 OLED 控制器**的完整支援，
並加入更彈性的顯示更新模式（PAGE / HORIZONTAL addressing）。

主要支援裝置：

- Solomon SSD1305
- Solomon SSD1306
- Solomon SSD1307
- Solomon SSD1309
- SinoWealth SH1106 (新增)

---

## ✨ 新增功能與改進

### ✔ SH1106 完整支援
SH1106 與 SSD1306 系列硬體差異包含：

- RAM 為 **132x64**（多出 2 列 column offset）
- 僅支援 **PAGE addressing mode**
- 不支援 `0x20` addressing mode command
- 不支援 `0x8D` charge pump command
- 預設 column offset = **2**

此版本的 driver 已內建這些差異化處理。

---

### ✔ 可設定的 Addressing Mode
使用 module parameter：
- addressing_mode=0 # HORIZONTAL
- addressing_mode=2 # PAGE (預設)


但若載入裝置為 SH1106，強制使用 PAGE addressing。

---

### ✔ PAGE 模式下的全新更新流程
PAGE 模式將顯示更新改為：

- 逐頁設定 `0xB0 + page`
- 設定 column offset（lower/upper column）
- 將 framebuffer 一整頁（128 bytes）直接寫出
- 不需 bit-repack（大幅提升 SH1106 相容性）

---

### ✔ HORIZONTAL 模式完全相容 SSD1306 原本行為
若 addressing_mode=0，則使用原本的算法：

- framebuffer 逐位元拆解
- 重新排列成 page 格式
- 透過 I²C 一次送出完整資料

---

### ✔ 新增 device-info 欄位：`column_offset`
用於控制 SH1106 vs SSD1306 的 RAM 位移：

- SSD1306/1307/1309 → offset = 0
- SH1106 → offset = 2


---

### ✔ reset-gpios 改為選擇性
若裝置樹沒有寫 reset-gpios：

- Driver 不會失敗
- 只跳過硬體 reset

---

## 📐 Device Tree 設定範例

### SSD1306 / SSD1307 / SSD1309

```dts
&i2c1 {
    oled@3c {
        compatible = "solomon,ssd1306fb-i2c";
        reg = <0x3c>;
        reset-gpios = <&gpio1 7 GPIO_ACTIVE_LOW>;
        solomon,width  = <128>;
        solomon,height = <64>;
    };
};
```

### SH1106

```dts
&i2c1 {
    oled@3c {
        compatible = "sinowealth,sh1106";
        reg = <0x3c>;

        /* SH1106 can work without hardware reset */
        solomon,width  = <128>;
        solomon,height = <64>;
    };
};
```

### 模組參數

```
選擇 addressing mode
modprobe ssd1307fb addressing_mode=0     # HORIZONTAL
modprobe ssd1307fb addressing_mode=2     # PAGE (default)

SH1106 會自動忽略此設定並強制 PAGE 模式。
```

