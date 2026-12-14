"""TOOL 04｜教材詞彙等級比對
貼上課文 → jieba 斷詞 → 對照國教院「臺灣華語文能力基準（TBCL）」詞語分級表，
標出每個詞的等級、超出目標程度的詞，以及（選填）尚未在已學教材中出現的詞。
"""
import io
import re
from pathlib import Path

import jieba
import pandas as pd
import streamlit as st
from opencc import OpenCC

st.set_page_config(page_title="教材詞彙等級比對", page_icon="📚", layout="wide")

DATA_DIR = Path(__file__).parent / "data"
SAMPLE_TEXT = (
    "小明這個週末打算去爬山。他星期六早上七點要跟朋友在捷運站見面，"
    "然後一起坐公車去陽明山。如果天氣不好，他們就去看電影。"
    "聽說山上的風景很美，而且空氣也很新鮮，所以小明非常期待。"
)
LEVEL_COLORS = {1: "#d8efe0", 2: "#c3e6cf", 3: "#e7f0c8", 4: "#fbecc0",
                5: "#f9d8b5", 6: "#f5c0a8", 7: "#efa9a0"}
UNLISTED = "未收錄"

# ---------- 斷詞 ----------
# jieba 內建詞典以簡體為主，直接切繁體容易切錯（如「聽說」→「聽／說」）。
# 做法：先轉成簡體斷詞，再依字元位置切回原文，所以顯示的仍是原本的繁體。
T2S = OpenCC("t2s")


def to_simp(s: str) -> str:
    out = T2S.convert(s)
    return out if len(out) == len(s) else s


def segment(text: str):
    simp = to_simp(text)
    tokens, pos = [], 0
    for t in jieba.lcut(simp):
        tokens.append(text[pos:pos + len(t)])
        pos += len(t)
    return tokens


def add_words(words):
    for w in words:
        jieba.add_word(to_simp(w), freq=2000)


# ---------- 詞表讀取 ----------

def read_table(src, name: str) -> pd.DataFrame:
    if name.lower().endswith((".xlsx", ".xls")):
        return pd.read_excel(src)
    raw = src.read() if hasattr(src, "read") else Path(src).read_bytes()
    for enc in ("utf-8-sig", "utf-8", "big5", "cp950"):
        try:
            return pd.read_csv(io.BytesIO(raw), encoding=enc)
        except Exception:
            continue
    raise ValueError("無法讀取檔案，請確認為 CSV 或 Excel 格式")


def guess_col(cols, keys):
    for k in keys:
        for c in cols:
            if k in str(c):
                return c
    return cols[0]


def parse_level(v):
    m = re.search(r"\d+", str(v))
    return int(m.group()) if m else None


def split_variants(word: str):
    """「一共/共」「爸爸(爸)」這類寫法拆成多個詞。"""
    parts = re.split(r"[／/()（）、,，\s]+", str(word))
    return [p for p in parts if p and re.search(r"[一-鿿]", p)]


@st.cache_data(show_spinner=False)
def build_lexicon(df: pd.DataFrame, word_col: str, level_col: str) -> dict:
    lex = {}
    for w, lv in zip(df[word_col], df[level_col]):
        level = parse_level(lv)
        if level is None:
            continue
        for v in split_variants(w):
            lex[v] = min(level, lex.get(v, 99))  # 多個等級時取最低級
    return lex


# ---------- 側邊欄：設定 ----------
st.sidebar.header("① 詞表設定")
bundled = sorted([p for p in DATA_DIR.glob("*") if p.suffix.lower() in (".csv", ".xlsx", ".xls")]) if DATA_DIR.exists() else []
options = [p.name for p in bundled] + ["上傳自己的詞表"]
choice = st.sidebar.selectbox("分級詞表", options)

df = None
if choice == "上傳自己的詞表":
    up = st.sidebar.file_uploader("上傳 CSV／Excel（需有「詞語」與「等級」兩欄）", type=["csv", "xlsx", "xls"])
    if up:
        df = read_table(up, up.name)
else:
    path = DATA_DIR / choice
    df = read_table(str(path), path.name) if path.suffix != ".csv" else read_table(path.open("rb"), path.name)

lexicon = {}
if df is not None and len(df.columns) >= 2:
    cols = list(df.columns)
    wc = st.sidebar.selectbox("詞語欄位", cols, index=cols.index(guess_col(cols, ["詞語", "詞彙", "詞", "word", "Word"])))
    lc = st.sidebar.selectbox("等級欄位", cols, index=cols.index(guess_col(cols, ["等級", "級", "level", "Level"])))
    lexicon = build_lexicon(df, wc, lc)
    st.sidebar.success(f"已載入 {len(lexicon):,} 個詞")
    add_words(lexicon)  # 讓 jieba 認得詞表裡的詞，斷詞更準

target = st.sidebar.select_slider("目標程度（TBCL 級別）", options=list(range(1, 8)), value=2,
                                  help="超過此級別的詞會被標為超綱詞")

st.sidebar.header("② 教材比對（選填）")
learned_raw = st.sidebar.text_area("學生已學過的詞（例如前幾課的生詞表）",
                                   height=120, placeholder="一行一個，或用頓號分隔")
learned = set(w for w in re.split(r"[\n、,，;；\s]+", learned_raw) if w)
add_words(learned)

# ---------- 主畫面 ----------
st.title("📚 教材詞彙等級比對")
st.caption("貼上課文，自動斷詞並對照國教院「臺灣華語文能力基準（TBCL）」詞語分級標準，找出超出學生程度的詞。")

if not lexicon:
    st.warning("尚未載入分級詞表。請到國教院網站下載 TBCL 詞語分級表，放進 `data/` 資料夾，或從左側上傳。")

if "text" not in st.session_state:
    st.session_state.text = ""
c1, c2 = st.columns([1, 5])
if c1.button("載入示例課文"):
    st.session_state.text = SAMPLE_TEXT
text = st.text_area("課文", key="text", height=180, placeholder="在這裡貼上課文⋯")

if text.strip() and lexicon:
    tokens = [t for t in segment(text) if re.search(r"[一-鿿]", t)]
    rows = {}
    for t in tokens:
        r = rows.setdefault(t, {"詞語": t, "次數": 0, "等級": lexicon.get(t)})
        r["次數"] += 1
    table = pd.DataFrame(rows.values())
    table["等級顯示"] = table["等級"].apply(lambda x: f"{int(x)} 級" if pd.notna(x) else UNLISTED)
    table["超綱"] = table["等級"].apply(lambda x: pd.isna(x) or x > target)
    if learned:
        table["已學過"] = table["詞語"].isin(learned)

    over = table[table["超綱"]]
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("總詞次", len(tokens))
    m2.metric("不重複詞數", len(table))
    in_range = (~table["超綱"]).sum()
    m3.metric(f"{target} 級以內", f"{in_range}（{in_range / len(table):.0%}）")
    m4.metric("超綱／未收錄", len(over))

    st.subheader("課文標示")
    st.caption("顏色越深等級越高；紅框為超綱詞，灰色虛線為分級表未收錄（多為專有名詞或詞組，請人工判斷）。")
    html = []
    for t in segment(text):
        lv = lexicon.get(t)
        if not re.search(r"[一-鿿]", t):
            html.append(t.replace("\n", "<br>"))
        elif lv is None:
            html.append(f"<span style='border-bottom:2px dashed #999' title='未收錄'>{t}</span>")
        else:
            border = "2px solid #c0392b" if lv > target else "none"
            html.append(f"<span title='{lv} 級' style='background:{LEVEL_COLORS.get(lv, '#eee')};"
                        f"border:{border};border-radius:4px;padding:1px 2px;margin:0 1px'>{t}</span>")
    st.markdown(f"<div style='font-size:1.25rem;line-height:2.4'>{''.join(html)}</div>", unsafe_allow_html=True)

    left, right = st.columns(2)
    with left:
        st.subheader("等級分布")
        dist = table.groupby("等級顯示")["詞語"].count()
        order = [f"{i} 級" for i in range(1, 8)] + [UNLISTED]
        dist = dist.reindex([o for o in order if o in dist.index])
        st.bar_chart(dist)
    with right:
        st.subheader(f"超出 {target} 級的詞（建議列為生詞或替換）")
        show = over.sort_values("等級", na_position="last")[["詞語", "等級顯示", "次數"] + (["已學過"] if learned else [])]
        st.dataframe(show, hide_index=True, width="stretch")

    if learned:
        new_words = table[~table["已學過"]]
        st.subheader("教材比對：課文中尚未學過的詞")
        st.write("、".join(new_words.sort_values("等級", na_position="last")["詞語"]))

    st.subheader("完整詞表")
    out = table.drop(columns=["等級"]).rename(columns={"等級顯示": "等級"})
    st.dataframe(out, hide_index=True, width="stretch")
    st.download_button("下載詞表（CSV，可用 Excel 開啟）", out.to_csv(index=False).encode("utf-8-sig"),
                       file_name="課文詞彙等級.csv", mime="text/csv")

st.divider()
st.markdown(
    "**相關官方資源：** "
    "[國教院 華語文語料庫與能力基準整合應用系統](https://coct.naer.edu.tw/)｜"
    "[教材編輯輔助系統（可查替換詞）](https://coct.naer.edu.tw/sentedit/)｜"
    "[分級標準檢索](https://coct.naer.edu.tw/standsys/)｜"
    "[字詞表下載](https://coct.naer.edu.tw/download/tech_report/)"
)
st.caption("說明：斷詞由 jieba 自動完成，可能把專有名詞或詞組切分不同，結果僅供備課參考。")
