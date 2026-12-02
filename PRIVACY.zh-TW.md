# QuadFight – 隱私權政策 🇹🇼

[English](PRIVACY.md) · **繁體中文**

_最後更新：2026-12-02（v1.1.0）_

QuadFight 是免費、非營利的個人興趣遊戲。**遊戲不會蒐集、傳送、販售或分享任何個人資料。**

## 遊戲會儲存什麼（只存在你的裝置上）
| 資料 | 用途 | 位置 |
|---|---|---|
| 設定（`settings.cfg`）：配色、音訊、按鍵設定、操作版型、各等級勝敗紀錄與實力估計 | 記住你的選擇 | 桌面版：Godot 使用者資料夾（Windows `%APPDATA%\Godot\app_userdata\QuadFight`、macOS `~/Library/Application Support/Godot/app_userdata/QuadFight`、Linux `~/.local/share/godot/app_userdata/QuadFight`）。網頁版：瀏覽器為該網站保留的本機儲存空間 |
| 本機排行榜（`scores.json`）：你輸入的玩家名稱、分數、行數、等級、日期 | 顯示排名畫面 | 同上 |

| 離線副本（僅網頁版）：由 service worker 快取的遊戲本身檔案 | 讓遊戲在沒有網路時也能啟動 | 瀏覽器為該網站保留的快取儲存空間 |

這些資料不會離開你的裝置。刪除該資料夾（或在瀏覽器清除網站資料）即可全部清除。

## 遊戲不會做的事
- 遊戲本身沒有網路連線（網頁版會像一般網頁一樣向主機下載遊戲檔案，並保留一份供離線使用）、沒有帳號、登入、分析、遙測、當機回報、廣告或內購。
- 不會存取你的相機、麥克風、位置、聯絡人，或自身資料夾以外的檔案。
- 遊戲本身不設定 Cookie。（網頁版只使用上述瀏覽器本機儲存空間。）

## 託管於 GitHub Pages 的網頁版
線上版由 GitHub Pages 提供。作為主機，GitHub 在你載入頁面時可能依
[GitHub 隱私權聲明](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement)
記錄 IP 位址等技術資料。作者無法取得這些紀錄，也沒有加入任何自己的追蹤。下載的桌面版完全不會發出網路請求。

## 兒童
遊戲不向任何人（包含兒童）蒐集資料。

## 異動與聯絡
若本政策有變更，會在本儲存庫發布新版並更新日期。
如有疑問，請到 <https://github.com/JFCC-GITHUB/quadFight/issues> 開 issue。

---
Made in Taiwan 🇹🇼 · 台灣製作 🇹🇼
