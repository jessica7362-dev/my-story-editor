import streamlit as st
import json
import os

FILENAME = "story.json"

# 設定網頁頁面標題與佈局
st.set_page_config(
    page_title="視覺化劇情腳本編輯器 (雲端版)",
    page_icon="📖",
    layout="wide"
)

# --- 資料載入與儲存函式 ---
def load_story():
    if os.path.exists(FILENAME):
        try:
            with open(FILENAME, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            st.error(f"讀取檔案失敗：{e}")
            return {}
    return {}

def save_story(data):
    with open(FILENAME, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# 使用 session_state 保持資料狀態
if "story_data" not in st.session_state:
    st.session_state.story_data = load_story()

# --- 主介面頁首 ---
st.title("📖 文字遊戲 - 雲端劇情腳本編輯器")
st.markdown("透過網頁介面新增、修改與管理 `story.json` 節點數據。")
st.divider()

# --- 側邊欄：功能選單與下載/儲存 ---
with st.sidebar:
    st.header("⚙️ 功能選單")
    menu_choice = st.radio("請選擇操作", ["➕ 新增 / 編輯節點", "📋 檢視所有節點", "💾 匯出 JSON 檔案"])
    
    st.divider()
    st.caption(f"目前總節點數量：**{len(st.session_state.story_data)}**")
    
    # 自動轉為 JSON 字串供下載
    json_str = json.dumps(st.session_state.story_data, ensure_ascii=False, indent=2)
    st.download_button(
        label="📥 下載 story.json 備份",
        data=json_str,
        file_name="story.json",
        mime="application/json"
    )

# ==========================================
# 功能 1：新增 / 編輯節點
# ==========================================
if menu_choice == "➕ 新增 / 編輯節點":
    st.subheader("📝 劇情節點編輯")

    # 選擇要新增還是修改現有節點
    existing_nodes = ["-- 建立新節點 --"] + list(st.session_state.story_data.keys())
    selected_node = st.selectbox("選擇要修改的現有節點（或選建立新節點）：", existing_nodes)

    # 預設變數初始化
    init_node_id = ""
    init_entry_conds = {}
    init_dialogues = [{"speaker": "", "text": ""}]
    init_advance_time = False
    init_day_add = False
    init_choices = []

    # 如果選中了現有節點，將資料帶入表單
    if selected_node != "-- 建立新節點 --":
        init_node_id = selected_node
        curr_data = st.session_state.story_data[selected_node]
        init_entry_conds = curr_data.get("entry_conditions", {})
        init_dialogues = curr_data.get("dialogues", [{"speaker": "", "text": ""}])
        init_advance_time = curr_data.get("effects", {}).get("advance_time", 0) > 0
        init_day_add = curr_data.get("effects", {}).get("day_add", 0) > 0
        init_choices = curr_data.get("choices", [])

    node_id = st.text_input("1. 節點唯一識別碼 (Node ID)：", value=init_node_id, placeholder="例如: day1_idle 或 search_bed")

    # --- 進入條件 (entry_conditions) ---
    with st.expander("🎯 設定自動跳轉進入條件 (entry_conditions)", expanded=False):
        st.caption("當選項跳轉為 AUTO 時，符合以下條件的節點會被系統自動選取：")
        c1, c2, c3 = st.columns(3)
        with c1:
            target_seq = st.number_input("限定目標順序 (target_seq)", min_value=0, value=init_entry_conds.get("target_seq", 0))
        with c2:
            period_opts = ["不限", "0: 早晨", "1: 下午", "2: 傍晚", "3: 深夜"]
            curr_p = init_entry_conds.get("period", None)
            p_index = curr_p + 1 if curr_p is not None else 0
            period_val = st.selectbox("限定時段 (period)", period_opts, index=p_index)
        with c3:
            target_day = st.number_input("限定天數 (day)", min_value=0, value=init_entry_conds.get("day", 0))

    # --- 對話清單設定 ---
    st.subheader("💬 對話列表 (多組會隨機挑選)")
    dialogues_list = []
    
    num_dialogues = st.number_input("對話組數", min_value=1, max_value=10, value=max(1, len(init_dialogues)))
    for i in range(int(num_dialogues)):
        d_speaker = init_dialogues[i]["speaker"] if i < len(init_dialogues) else ""
        d_text = init_dialogues[i]["text"] if i < len(init_dialogues) else ""
        
        col_spk, col_txt = st.columns([1, 3])
        with col_spk:
            spk = st.text_input(f"發言者 #{i+1}", value=d_speaker, key=f"spk_{i}")
        with col_txt:
            txt = st.text_input(f"對話內容 #{i+1}", value=d_text, key=f"txt_{i}")
        dialogues_list.append({"speaker": spk, "text": txt})

    # --- 進入節點自動效果 ---
    st.subheader("⚡ 進入此頁面的自動效果")
    e_col1, e_col2 = st.columns(2)
    with e_col1:
        eff_advance_time = st.checkbox("進入自動消耗 1 個時段", value=init_advance_time)
    with e_col2:
        eff_day_add = st.checkbox("進入自動增加 1 天", value=init_day_add)

    # --- 選項設定 ---
    st.subheader("🔘 選項按鈕設定")
    choices_list = []
    num_choices = st.number_input("選項數量", min_value=0, max_value=5, value=len(init_choices))

    for idx in range(int(num_choices)):
        st.markdown(f"**👉 選項 #{idx+1}**")
        c_data = init_choices[idx] if idx < len(init_choices) else {}
        
        c_text = st.text_input(f"按鈕顯示文字 #{idx+1}", value=c_data.get("text", ""), key=f"c_text_{idx}")
        c_next = st.text_input(f"跳轉目標 ID (填 AUTO 則自動計算) #{idx+1}", value=c_data.get("next_node", "AUTO"), key=f"c_next_{idx}")
        
        # 簡易設定選項效果
        with st.expander(f"設定選項 #{idx+1} 的觸發條件與消耗效果"):
            cond = c_data.get("conditions", {})
            eff = c_data.get("effects", {})
            stats = eff.get("stats", {})
            flags = eff.get("flags", {})

            st.write("▼ **點擊後的狀態變化**")
            chg_time = st.checkbox("消耗 1 個時段", value=eff.get("advance_time", 0) > 0, key=f"chg_time_{idx}")
            chg_seq = st.number_input("順序推進 (seq_add)", value=eff.get("seq_add", 0), key=f"chg_seq_{idx}")
            
            sc1, sc2, sc3 = st.columns(3)
            with sc1: chg_love = st.number_input("愛意變動", value=stats.get("love", 0), key=f"chg_love_{idx}")
            with sc2: chg_sanity = st.number_input("理智變動", value=stats.get("sanity", 0), key=f"chg_sanity_{idx}")
            with sc3: chg_madness = st.number_input("瘋狂變動", value=stats.get("madness", 0), key=f"chg_madness_{idx}")

            # 構建選項物件
            choice_obj = {
                "text": c_text,
                "next_node": c_next,
            }
            
            # 建立效果字典
            effects_obj = {}
            if chg_time: effects_obj["advance_time"] = 1
            if chg_seq != 0: effects_obj["seq_add"] = chg_seq
            
            stats_obj = {}
            if chg_love != 0: stats_obj["love"] = chg_love
            if chg_sanity != 0: stats_obj["sanity"] = chg_sanity
            if chg_madness != 0: stats_obj["madness"] = chg_madness
            if stats_obj: effects_obj["stats"] = stats_obj
            
            if effects_obj: choice_obj["effects"] = effects_obj
            choices_list.append(choice_obj)

    st.divider()

    # --- 儲存按鈕 ---
    if st.button("💾 儲存節點至劇本庫", type="primary"):
        if not node_id:
            st.error("請輸入【節點唯一識別碼 (Node ID)】！")
        else:
            # 組裝最終 Node 物件
            node_payload = {
                "dialogues": [d for d in dialogues_list if d["speaker"] or d["text"]],
                "choices": choices_list
            }

            # 組合 entry_conditions
            entry_obj = {}
            if target_seq > 0: entry_obj["target_seq"] = target_seq
            if period_val != "不限": entry_obj["period"] = int(period_val.split(":")[0])
            if target_day > 0: entry_obj["day"] = target_day
            if entry_obj: node_payload["entry_conditions"] = entry_obj

            # 組合進入效果
            node_eff = {}
            if eff_advance_time: node_eff["advance_time"] = 1
            if eff_day_add: node_eff["day_add"] = 1
            if node_eff: node_payload["effects"] = node_eff

            # 更新至 session_state 並寫入檔案
            st.session_state.story_data[node_id] = node_payload
            save_story(st.session_state.story_data)
            st.success(f"🎉 節點 `{node_id}` 儲存成功！")

# ==========================================
# 功能 2：檢視所有節點
# ==========================================
elif menu_choice == "📋 檢視所有節點":
    st.subheader("📋 現有劇情節點列表")
    
    if not st.session_state.story_data:
        st.info("目前劇本庫沒有任何資料。")
    else:
        for nid, ndata in st.session_state.story_data.items():
            with st.expander(f"📍 節點 ID: **{nid}** (對話: {len(ndata.get('dialogues', []))} 組 / 選項: {len(ndata.get('choices', []))} 個)"):
                st.json(ndata)

# ==========================================
# 功能 3：匯出 / 匯入 JSON
# ==========================================
elif menu_choice == "💾 匯出 JSON 檔案":
    st.subheader("💾 JSON 檔案總覽與匯入")
    st.json(st.session_state.story_data)