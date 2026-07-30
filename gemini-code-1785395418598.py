import streamlit as st
import json
import os

FILENAME = "story.json"

st.set_page_config(page_title="劇情腳本編輯器 (雲端版)", page_icon="📖", layout="wide")

def load_story():
    if os.path.exists(FILENAME):
        try:
            with open(FILENAME, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception: return {}
    return {}

def save_story(data):
    with open(FILENAME, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

if "story_data" not in st.session_state:
    st.session_state.story_data = load_story()

st.title("📖 文字遊戲 - 雲端劇情腳本編輯器")

with st.sidebar:
    st.header("⚙️ 功能選單")
    menu_choice = st.radio("請選擇操作", ["➕ 新增 / 編輯節點", "📋 檢視所有節點", "💾 匯出 JSON"])
    st.divider()
    json_str = json.dumps(st.session_state.story_data, ensure_ascii=False, indent=2)
    st.download_button(label="📥 下載 story.json", data=json_str, file_name="story.json", mime="application/json")

# --- 新增 / 編輯邏輯 ---
if menu_choice == "➕ 新增 / 編輯節點":
    existing_nodes = ["-- 建立新節點 --"] + list(st.session_state.story_data.keys())
    selected_node = st.selectbox("選擇節點：", existing_nodes)

    # 初始化變數
    init_node_id = selected_node if selected_node != "-- 建立新節點 --" else ""
    curr = st.session_state.story_data.get(selected_node, {}) if selected_node != "-- 建立新節點 --" else {}
    
    node_id = st.text_input("1. 節點唯一識別碼 (ID)：", value=init_node_id)

    # 進入條件
    with st.expander("🎯 設定自動跳轉進入條件 (entry_conditions)"):
        e_cond = curr.get("entry_conditions", {})
        c1, c2, c3 = st.columns(3)
        with c1: t_seq = st.number_input("限定順序 (target_seq)", value=e_cond.get("target_seq", 0))
        with c2: 
            p_val = st.selectbox("限定時段", ["不限", "0:早晨", "1:下午", "2:傍晚", "3:深夜"], index=(e_cond.get("period", -1)+1))
        with c3: t_day = st.number_input("限定天數 (day)", value=e_cond.get("day", 0))

    # 對話
    st.subheader("💬 對話列表 (隨機抽取一組顯示)")
    init_dialogs = curr.get("dialogues", [{"speaker": "", "text": ""}])
    num_d = st.number_input("對話組數", min_value=1, value=len(init_dialogs))
    dialogues_list = []
    for i in range(int(num_d)):
        d_curr = init_dialogs[i] if i < len(init_dialogs) else {"speaker": "", "text": ""}
        col1, col2 = st.columns([1, 3])
        with col1: spk = st.text_input(f"發言者 #{i+1}", value=d_curr["speaker"], key=f"spk_{i}")
        with col2: txt = st.text_input(f"內容 #{i+1}", value=d_curr["text"], key=f"txt_{i}")
        dialogues_list.append({"speaker": spk, "text": txt})

    # 選項
    st.subheader("🔘 選項按鈕設定")
    init_choices = curr.get("choices", [])
    num_c = st.number_input("選項數量", min_value=0, max_value=5, value=len(init_choices))
    choices_list = []
    for idx in range(int(num_c)):
        with st.expander(f"👉 選項 #{idx+1} 設定", expanded=True):
            c_curr = init_choices[idx] if idx < len(init_choices) else {}
            c_txt = st.text_input(f"按鈕文字", value=c_curr.get("text", ""), key=f"ct_{idx}")
            c_nxt = st.text_input(f"跳轉 ID (或填 AUTO)", value=c_curr.get("next_node", "AUTO"), key=f"cn_{idx}")
            
            eff = c_curr.get("effects", {})
            st.markdown("---")
            st.write("▼ **屬性變動與推進**")
            sc1, sc2, sc3, sc4 = st.columns(4)
            with sc1: chg_time = st.checkbox("消耗 1 時段", value=eff.get("advance_time", 0)>0, key=f"ctime_{idx}")
            with sc2: chg_seq = st.number_input("Seq 增加", value=eff.get("seq_add", 0), key=f"cseq_{idx}")
            with sc3: chg_love = st.number_input("愛意變動", value=eff.get("stats", {}).get("love", 0), key=f"clove_{idx}")
            with sc4: chg_sanity = st.number_input("理智變動", value=eff.get("stats", {}).get("sanity", 0), key=f"csanity_{idx}")

            st.write("▼ **觸發/獲得標籤 (Flags)**")
            f1, f2, f3 = st.columns(3)
            curr_f = eff.get("flags", {})
            with f1:
                fp = st.checkbox("獲得【石榴】", value=curr_f.get("pomegranate", False), key=f"fp_{idx}")
                fs = st.checkbox("獲得【安眠藥】", value=curr_f.get("fs_{idx}", False), key=f"fs_{idx}")
            with f2:
                fk = st.checkbox("觸發【殺害】", value=curr_f.get("kill", False), key=f"fk_{idx}")
                fg = st.checkbox("發現【大門】", value=curr_f.get("gate", False), key=f"fg_{idx}")
            with f3:
                fpo = st.checkbox("觸發【報警】", value=curr_f.get("police", False), key=f"fpo_{idx}")
                fd = st.checkbox("寫過【日記】", value=curr_f.get("diary", False), key=f"fd_{idx}")

            # 組合選項資料
            c_obj = {"text": c_txt, "next_node": c_nxt, "effects": {}}
            if chg_time: c_obj["effects"]["advance_time"] = 1
            if chg_seq != 0: c_obj["effects"]["seq_add"] = chg_seq
            
            stats = {}
            if chg_love != 0: stats["love"] = chg_love
            if chg_sanity != 0: stats["sanity"] = chg_sanity
            if stats: c_obj["effects"]["stats"] = stats

            flags = {}
            if fp: flags["pomegranate"] = True
            if fs: flags["sleeping_pill"] = True
            if fk: flags["kill"] = True
            if fg: flags["gate"] = True
            if fpo: flags["police"] = True
            if fd: flags["diary"] = True
            if flags: c_obj["effects"]["flags"] = flags
            
            choices_list.append(c_obj)

    if st.button("💾 儲存節點", type="primary"):
        node_payload = {"dialogues": dialogues_list, "choices": choices_list}
        # 處理進入條件
        e_obj = {}
        if t_seq > 0: e_obj["target_seq"] = t_seq
        if p_val != "不限": e_obj["period"] = int(p_val.split(":")[0])
        if t_day > 0: e_obj["day"] = t_day
        if e_obj: node_payload["entry_conditions"] = e_obj
        
        st.session_state.story_data[node_id] = node_payload
        save_story(st.session_state.story_data)
        st.success(f"節點 {node_id} 已儲存！")

elif menu_choice == "📋 檢視所有節點":
    st.json(st.session_state.story_data)
