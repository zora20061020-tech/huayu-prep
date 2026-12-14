"""TOOL 07｜課文分層閱讀材料生成器（自創 B）
解決的教學問題：同一班學生程度落差大，老師常需要把同一篇課文改做成好幾個版本。
貼上課文 → 一鍵產出：拼音／注音對照版、挖空版（附詞庫）、句序重組版、答案卷，可下載列印。
"""
import html
import random
import re

import jieba
import jieba.posseg as pseg
import streamlit as st
from opencc import OpenCC
from pypinyin import Style, pinyin

st.set_page_config(page_title="課文分層閱讀材料生成器", page_icon="📝", layout="wide")

SAMPLE = ("小明這個週末打算去爬山。他星期六早上七點要跟朋友在捷運站見面，然後一起坐公車去陽明山。"
          "如果天氣不好，他們就去看電影。聽說山上的風景很美，而且空氣也很新鮮，所以小明非常期待。")
HAN = re.compile(r"[一-鿿]+")


def ruby(text: str, style) -> str:
    """把漢字加上 <ruby> 標音；非漢字原樣保留。"""
    out, pos = [], 0
    for m in HAN.finditer(text):
        out.append(html.escape(text[pos:m.start()]).replace("\n", "<br>"))
        run = m.group()
        for ch, py in zip(run, pinyin(run, style=style)):
            out.append(f"<ruby>{ch}<rt>{py[0]}</rt></ruby>")
        pos = m.end()
    out.append(html.escape(text[pos:]).replace("\n", "<br>"))
    return "".join(out)


def split_sentences(text: str):
    parts = re.findall(r"[^。！？!?\n]+[。！？!?]?", text)
    return [p.strip() for p in parts if p.strip()]


def auto_targets(text: str, n: int, seed: int):
    """自動挑選挖空詞：兩字以上的名詞、動詞、形容詞、副詞。"""
    simp = OpenCC("t2s").convert(text)
    if len(simp) != len(text):
        simp = text
    cands, pos = [], 0
    for sw, flag in pseg.cut(simp):  # 轉簡體斷詞較準，再對回原文
        w = text[pos:pos + len(sw)]
        pos += len(sw)
        proper = flag in ("nr", "ns", "nt", "nz")  # 人名、地名等專有名詞不挖空
        if len(w) >= 2 and flag[:1] in ("n", "v", "a", "d") and not proper and w not in cands:
            cands.append(w)
    random.Random(seed).shuffle(cands)
    return cands[:n]


def make_cloze(text: str, targets):
    """把目標詞換成編號空格，回傳 (挖空文本HTML, 答案列表)。"""
    if not targets:
        return html.escape(text), []
    pattern = re.compile("|".join(sorted(map(re.escape, targets), key=len, reverse=True)))
    answers = []

    def repl(m):
        answers.append(m.group())
        return f"\x00{len(answers)}\x00"

    masked = pattern.sub(repl, text)
    out = html.escape(masked).replace("\n", "<br>")
    out = re.sub(r"\x00(\d+)\x00", lambda m: f"<span class='blank'>（{m.group(1)}）＿＿＿＿</span>", out)
    return out, answers


# ---------- 介面 ----------
st.title("📝 課文分層閱讀材料生成器")
st.caption("一篇課文，自動產出不同難度的閱讀與練習版本，照顧班上不同程度的學生。")
with st.expander("這個工具解決什麼問題？", expanded=False):
    st.markdown(
        "- **程度落差**：程度較弱的學生需要標音輔助，程度較好的學生需要更有挑戰的練習。\n"
        "- **備課耗時**：手動製作標音版、挖空版、重組題，一篇課文常要花上半小時以上。\n"
        "- **做法**：貼上課文，選擇版本，一鍵產出並下載成可列印的檔案。"
    )

if "src" not in st.session_state:
    st.session_state.src = ""
if st.button("載入示例課文"):
    st.session_state.src = SAMPLE
text = st.text_area("課文", key="src", height=160, placeholder="在這裡貼上課文⋯")

c1, c2, c3 = st.columns(3)
with c1:
    phon = st.radio("標音系統", ["漢語拼音", "注音符號"], horizontal=True)
with c2:
    mode = st.radio("挖空詞", ["自動挑選", "自己指定"], horizontal=True)
with c3:
    versions = st.multiselect("要產生的版本", ["標音對照版", "挖空版", "句序重組版"],
                              default=["標音對照版", "挖空版", "句序重組版"])

if mode == "自己指定":
    targets = [w for w in re.split(r"[\n、,，;；\s]+", st.text_input("挖空的詞（用頓號分隔，通常是本課生詞）")) if w]
else:
    n = st.slider("挖空數量", 3, 15, 6)
    seed = st.number_input("隨機種子（換個數字就會挑不同的詞）", value=1, step=1)
    targets = auto_targets(text, n, int(seed)) if text.strip() else []

if not text.strip():
    st.info("請先貼上課文，或按「載入示例課文」。")
    st.stop()

style = Style.TONE if phon == "漢語拼音" else Style.BOPOMOFO
sections, answer_html = [], []

if "標音對照版" in versions:
    sections.append(("標音對照版（輔助閱讀）", f"<div class='ruby'>{ruby(text, style)}</div>"))

if "挖空版" in versions:
    cloze, ans = make_cloze(text, targets)
    bank = sorted(set(ans), key=lambda _: random.random())
    sections.append(("挖空版（選詞填空）",
                     f"<div class='bank'>詞庫：{'　'.join(html.escape(b) for b in bank)}</div><div class='txt'>{cloze}</div>"))
    answer_html.append("<h3>挖空版</h3><ol>" + "".join(f"<li>{html.escape(a)}</li>" for a in ans) + "</ol>")

if "句序重組版" in versions:
    sents = split_sentences(text)
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    shuffled = sents[:]
    random.Random(len(text)).shuffle(shuffled)
    if len(sents) > 1 and shuffled == sents:
        shuffled = sents[1:] + sents[:1]
    items = "".join(f"<li><b>{letters[i]}.</b> {html.escape(s)}</li>" for i, s in enumerate(shuffled))
    sections.append(("句序重組版（排出正確順序）",
                     f"<ul class='sents'>{items}</ul><p>正確順序：＿＿＿＿＿＿＿＿＿＿＿＿</p>"))
    order = " → ".join(letters[shuffled.index(s)] for s in sents)
    answer_html.append(f"<h3>句序重組版</h3><p>{order}</p>")

CSS = """
<style>
.ws{font-family:'Noto Sans TC','PingFang TC','Microsoft JhengHei',sans-serif;color:#1f2a33}
.ws h2{border-left:5px solid #b5452f;padding-left:10px;font-size:1.15rem;margin:26px 0 10px}
.ws .ruby{font-size:1.5rem;line-height:3}
.ws rt{font-size:.6em;color:#2f6f8f}
.ws .txt{font-size:1.2rem;line-height:2.4}
.ws .blank{color:#b5452f;white-space:nowrap}
.ws .bank{border:1px dashed #b5452f;border-radius:8px;padding:8px 12px;margin-bottom:10px;font-size:1.1rem}
.ws .sents{list-style:none;padding:0;font-size:1.15rem;line-height:2}
.ws .ans{background:#fbf3ee;border-radius:8px;padding:6px 16px;margin-top:20px}
@media print{.ws h2{page-break-before:auto}.ws .ans{page-break-before:always}}
</style>"""

body = "".join(f"<h2>{t}</h2>{c}" for t, c in sections)
ans_block = f"<div class='ans'><h2>答案卷（教師用）</h2>{''.join(answer_html)}</div>" if answer_html else ""
st.markdown(CSS + f"<div class='ws'>{body}{ans_block}</div>", unsafe_allow_html=True)

full = (f"<!DOCTYPE html><html lang='zh-Hant'><head><meta charset='utf-8'><title>課文分層閱讀材料</title>{CSS}</head>"
        f"<body class='ws' style='max-width:800px;margin:30px auto'><p>姓名：＿＿＿＿＿＿　日期：＿＿＿＿＿＿</p>"
        f"{body}{ans_block}</body></html>")
st.download_button("下載可列印版本（HTML，用瀏覽器開啟後按列印即可存成 PDF）", full.encode("utf-8"),
                   file_name="課文分層閱讀材料.html", mime="text/html")
st.caption("標音由 pypinyin 自動產生，多音字可能有誤，列印前請快速檢查。")
