// 共用小工具：複製、提示訊息、讀取多行輸入
function toast(msg){
  let t=document.querySelector('.toast');
  if(!t){t=document.createElement('div');t.className='toast';document.body.appendChild(t);}
  t.textContent=msg;t.classList.add('show');
  clearTimeout(t._h);t._h=setTimeout(()=>t.classList.remove('show'),1800);
}
async function copyText(id){
  const el=document.getElementById(id);
  const text=el.value!==undefined?el.value:el.innerText;
  if(!text.trim()){toast('請先產生內容');return;}
  try{await navigator.clipboard.writeText(text);toast('已複製到剪貼簿');}
  catch(e){const r=document.createRange();r.selectNodeContents(el);const s=getSelection();s.removeAllRanges();s.addRange(r);toast('請按 Ctrl+C 複製');}
}
// 把「一行一個」或以頓號、逗號、空白分隔的輸入轉成陣列
function splitItems(str){
  return str.split(/[\n,，、;；]+/).map(s=>s.trim()).filter(Boolean);
}
function val(id){return document.getElementById(id).value.trim();}
function checked(name){return [...document.querySelectorAll(`input[name="${name}"]:checked`)].map(e=>e.value);}
function esc(s){return s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}

// ---- 在「華語備課島」關卡視窗中開啟時 ----
(function(){
  const inFrame = window !== window.parent;
  if (inFrame) {
    // 隱藏「返回首頁」標題列，由外層地圖負責返回
    const st = document.createElement('style');
    st.textContent = 'header.top{display:none!important}';
    document.head.appendChild(st);
  }
  // 按下按鈕後，若已產出內容，通知外層地圖「完成關卡」
  document.addEventListener('click', e => {
    const b = e.target.closest('button');
    if (!b || !inFrame) return;
    setTimeout(() => {
      const ids = ['out', 'out2', 'sheets', 'groups', 'result'];
      const has = ids.some(id => { const el = document.getElementById(id); return el && el.innerText.trim().length > 0; });
      if (has) window.parent.postMessage({ type: 'quest-done' }, '*');
    }, 400);
  });
})();
