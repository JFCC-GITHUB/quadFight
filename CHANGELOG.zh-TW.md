# 更新紀錄 🇹🇼

[English](CHANGELOG.md) · **繁體中文**

格式參考 [Keep a Changelog](https://keepachangelog.com/zh-TW/1.1.0/)；版本號遵循[語意化版本](https://semver.org/lang/zh-TW/)。

## [未發佈]
### 變更
- **觸控操作：預設改為 DRAG（拖曳）。** 在畫面左半邊任何地方拖曳就能移動方塊，往下拉是軟降；右邊是大按鈕。原有玩家會自動切換一次，按鈕版型仍可在 OPTIONS → TOUCH 選擇。
- 角色進場走路更自然：步伐加大、走路時側身，腳不再在地上滑。
- 角色表面更乾淨：孤立的亮點和暗點少了約一半。

### 新增
- **OPTIONS → RULES**：對戰的三個選用規則，預設全部關閉：垃圾落點預告、逆轉機會、差一點。

### 修正
- 觸控：消行時按下的方向會被忽略，要重按才有反應。
- 觸控：手指滑出按住的按鈕再滑回來，不會繼續移動。

## [1.2.0] – 2026-12-22
### 變更
- **全新方塊美術**：略為俯視的立體方塊，每種方塊有不同刻紋；消行時方塊切片飛散。
- **全新角色**：12 個角色（和黑暗版）改成同風格的全身疊層像素角色，站在盤面兩側。
- **角色動作**：走路進場、出招、受擊後仰；獲勝轉一圈，落敗切片散開，之後才出現結果卡。
- **12 組招式特效**全部以同樣風格重畫。
- **全面道場風**：木造與石板的面板、按鈕，懸掛的標題招牌，像素圖示，新的 App 圖示。
- 背景改為道場的 **Night、Dusk、Day**（夜晚、黃昏、白天；原本的 Nebula、Midnight 變成 Night，Sunset 變成 Dusk）。
- Candy 配色改為 **Dojo**（新的預設）；Neon、Pastel、Colorblind 配色不變。

### 新增
- **SPEED TEST**（標題畫面 → OPTIONS → COLORS）：跑 10 秒負擔最重的對戰畫面，顯示實測 fps。

### 修正
- 對戰開場畫面中較長的角色名字會被切掉。
- macOS 版的 App 版本號一直顯示 1.0.1。

## [1.1.0] – 2026-12-02
### 新增
- **離線遊玩／安裝成 App（網頁版）：** 第一次開啟時由 service worker 把遊戲快取下來，之後沒有網路也能啟動
  （iOS 可加入主畫面，桌面瀏覽器可選「安裝」）。附網頁 App 設定檔與主畫面圖示（`assets/pwa_*.png`，由 `tools/gen_assets.py` 生成）。
- 錦標賽新增 **SUPER EASY**（超簡單）難度（CPU Lv 1–5）；錦標賽現在有四種難度。

### 變更
- CPU Lv 1 變得更簡單。
- 錦標賽難度的儲存欄位改名（`tour_range`）：舊的選擇會重設為 NORMAL 一次。

## [1.0.1] – 2026-11-28
### 變更
- **授權由 MIT 改為 PolyForm Noncommercial License 1.0.0**：非商業用途免費，商業使用需取得作者書面許可。
  v1.0.0 以 MIT 發行，仍可依 MIT 使用。第三方元件仍依各自授權。
- 更新 README、第三方聲明、授權摘要（`LICENSE.zh-TW.md`）、貢獻條款與檔案中繼資料。

## [1.0.0] – 2026-11-28
首次公開發行。請見 [RELEASE_NOTES.zh-TW.md](RELEASE_NOTES.zh-TW.md)。

### 新增
- Windows（x64）、macOS（Universal）、Linux（x86-64）桌面版與網頁版；GitHub Actions 發行流程，附 SHA-256 校驗碼。
- 應用程式圖示（`.ico` / `.icns` / PNG），由 `tools/gen_assets.py` 生成。
- 英文與繁體中文文件：README、發行說明、更新紀錄、隱私權政策、第三方聲明、授權中文譯本。
- Godot 引擎授權文件放在 `licenses/godot/`。
- 2 PLAYERS 雙人對戰（同一台電腦或平板）、PRACTICE 練習、CPU 暫存與預看、實力估計、對戰統計。
- TOURNAMENT 錦標賽（5 場＋黑暗版自己魔王、續關、獎勵關）、LADDER 天梯、12 位有絕招與主題曲的角色、CPU Lv 1–20。
- 橫向版面、可自訂按鍵、手機／電腦操作版型、全螢幕按鈕。
- 選項：方塊配色 4 種、背景 3 種、音效風格 2 種、原創音樂風格 7 種。

### 變更
- 專案設定：啟用 ETC2/ASTC 貼圖匯入（macOS Universal 匯出所需）。
- README 拆成英文（`README.md`）與繁體中文（`README.zh-TW.md`）。

### 法律
- MIT 授權（自 v1.0.1 起由 PolyForm Noncommercial 取代）；免費、非營利；不含第三方商標、美術或音訊。

---
Made in Taiwan 🇹🇼 · 台灣製作 🇹🇼
