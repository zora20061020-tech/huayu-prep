# 華語備課工作站

「多媒體與華語教學」期末專題：AI 輔助華語備課系統。

## 檔案結構

```
huayu-prep/
├── index.html                  ← 整合首頁（GitHub Pages 入口）
├── assets/  style.css, common.js
├── tools/                      ← HTML 工具（GitHub Pages）
│   ├── vocab-prompt.html       TOOL 01 生詞簡報提示詞生成器
│   ├── grammar-prompt.html     TOOL 02 語法點簡報提示詞生成器
│   ├── visual-prompt.html      TOOL 03 生詞示意圖／影片提示詞生成器
│   ├── level-checker.html      TOOL 04 教材詞彙等級比對（HTML 版）
│   ├── info-gap.html           TOOL 05 Information Gap 工作單生成器
│   ├── tone-trainer.html       TOOL 06 聲調聽辨練習生成器（自創 A）
│   ├── text-variants.html      TOOL 07 課文分層閱讀材料生成器（自創 B，HTML 版）
│   └── error-prompt.html       TOOL 08 學生偏誤分析提示詞生成器（自創 C）
└── streamlit/                  ← 選用：同兩個工具的 Python 版（Streamlit Cloud）
    ├── level_checker/          TOOL 04 教材詞彙等級比對
    │   ├── app.py
    │   ├── requirements.txt
    │   └── data/               ← 放 TBCL 詞語分級表（見下方步驟 2）
    └── text_variants/          TOOL 07 課文分層閱讀材料生成器（自創 B）
        ├── app.py
        └── requirements.txt
```

> 所有 8 個工具都已有 HTML 版，只上傳 GitHub Pages 就能全部使用。
> 老師課程目標有提到「部署至 Streamlit Cloud」，如果想展示這項能力，可以另外部署 `streamlit/` 裡的 Python 版（步驟 4、5），沒有部署也不影響網站運作。

## 部署步驟

### 1. 建立 GitHub 儲存庫（注意匿名）
- 盲測要求頁面不能出現姓名或學號。GitHub Pages 網址是 `帳號名稱.github.io`，**如果帳號名稱是本名或學號，請另外註冊一個匿名帳號**。
- 新增一個 Public repository，例如 `huayu-prep`，把整個資料夾的檔案上傳（可以直接把檔案拖進 GitHub 網頁的「Add file → Upload files」）。

### 2. 準備國教院 TBCL 詞語分級表（TOOL 04 必做）
《華語八千詞表》已在 2021 年停止提供，TOCFL 現在改以國教院的「臺灣華語文能力基準（TBCL）」為準。
1. 到國教院字詞表下載頁：https://coct.naer.edu.tw/download/tech_report/
2. 下載「詞語分級標準」詞表（Excel 或 CSV）。
3. HTML 版：打開 TOOL 04 上傳一次即可，瀏覽器會記住（只記在那台電腦）。
4. Python 版（選用）：放進 `streamlit/level_checker/data/`。

> 注意：評審用的是他們自己的電腦，看不到你上傳過的詞表，需要自己上傳一次。可以在首頁或作業說明附上 TBCL 下載網址，方便評審使用。

### 3. 開啟 GitHub Pages
Repository → Settings → Pages → Source 選 `Deploy from a branch`，Branch 選 `main`、資料夾選 `/ (root)` → Save。
幾分鐘後網址是：`https://帳號名稱.github.io/huayu-prep/`

### 4.（選用）部署兩個 Streamlit App
到 https://share.streamlit.io 用 GitHub 登入 → Create app → 選擇這個 repo：
| App | Main file path |
|---|---|
| 詞彙等級比對 | `streamlit/level_checker/app.py` |
| 分層閱讀材料 | `streamlit/text_variants/app.py` |

可以在進階設定裡自訂網址（例如 `huayu-level.streamlit.app`），網址同樣不要用本名。

### 5.（選用）把 Streamlit 網址放進首頁
打開 `index.html`，在 `const Q=[` 裡找到 `level` 和 `variant` 兩行，把 `url:'tools/⋯.html'` 換成 Streamlit 網址，並在該行最後加上 `ext:true`，關卡就會改成開新分頁前往 Streamlit。

## 交件前檢查清單
- [ ] 首頁與每個工具都沒有姓名、學號
- [ ] 8 個工具都能從首頁點進去
- [ ] 用一篇**新的**課文（不是示例）把每個工具都跑一遍
- [ ] TOOL 04 用 TBCL 詞表實測過
- [ ] 用手機打開首頁檢查排版
- [ ] 若有部署 Streamlit：App 一段時間沒人用會休眠，評選期間記得先打開喚醒

## 決賽 3 分鐘展示建議
1. **30 秒｜痛點**：用一個真實情境開場，例如「班上同時有完全看不懂漢字和已經能讀課文的學生」。
2. **90 秒｜自創工具實際操作**：用同一篇課文依序展示 TOOL 06 聲調聽辨（現場播放）→ TOOL 07 分層材料 → TOOL 04 等級比對。
3. **30 秒｜效益**：比較使用前後的備課時間，例如「原本 40 分鐘 → 現在 3 分鐘」。
4. **30 秒｜設計理念**：說明背後的教學原則，例如三層操練、具體到抽象的視覺化策略、偏誤分類。

## 使用的技術
- HTML／CSS／JavaScript（工具在瀏覽器端執行，不需要後端）
- [pinyin-pro](https://github.com/zh-lx/pinyin-pro)：TOOL 06、07 自動標音（注音由程式自行轉換）
- Intl.Segmenter：瀏覽器內建中文斷詞（TOOL 04、07）
- SheetJS：TOOL 04 讀取 Excel 詞表
- Web Speech API：TOOL 06 發音播放；Web Audio API：首頁 8-bit 配樂
- Python、Streamlit、jieba（斷詞）、OpenCC（繁簡轉換輔助斷詞）、pypinyin（拼音／注音）
