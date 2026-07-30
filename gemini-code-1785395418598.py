import json
import os
import streamlit as st

FILENAME = "story.json"

st.set_page_config(page_title="劇情腳本編輯器 (雲端版)", page_icon="📖", layout="wide")


def load_story():
    if os.path.exists(FILENAME):
        try:
            with open(FILENAME, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_story(data):
    with open(FILENAME, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


if "story_data" not in st.session_state:
    st.session_state.story_data = load_story()

st.title("📖 文字遊戲 - 雲端劇情腳本編輯器")

# --- 側邊欄 ---
with st.sidebar:
    st.header("⚙️ 功能選單")
    menu_choice = st.radio(
        "請選擇操作", ["➕ 新增 / 編輯節點", "📋 檢視所有節點", "💾 匯出 JSON"]
    )
    st.divider()
    st.caption(f"目前總節點數量：**{len(st.session_state.story_data)}**")
    json_str = json.dumps(
        st.session_state.story_data, ensure_ascii=False, indent=2
    )
    st.download_button(
        label="📥 下載 story.json",
        data=json_str,
        file_name="story.json",
        mime="application/json",
    )

# ==========================================
# 功能 1：新增 / 編輯節點
# ==========================================
if menu_choice == "➕ 新增 / 編輯節點":
    existing_nodes = ["-- 建立新節點 --"] + list(
        st.session_state.story_data.keys()
    )
    selected_node = st.selectbox("選擇節點：", existing_nodes)

    init_node_id = selected_node if selected_node != "-- 建立新節點 --" else ""
    curr = (
        st.session_state.story_data.get(selected_node, {})
        if selected_node != "-- 建立新節點 --"
        else {}
    )

    node_id = st.text_input(
        "1. 節點唯一識別碼 (Node ID)：",
        value=init_node_id,
        placeholder="例如: day1_idle 或 search_bed",
    )

    # 進入條件
    with st.expander("🎯 設定自動跳轉進入條件 (entry_conditions)"):
        e_cond = curr.get("entry_conditions", {})
        c1, c2, c3 = st.columns(3)
        with c1:
            t_seq = st.number_input(
                "限定順序 (target_seq)", value=e_cond.get("target_seq", 0)
            )
        with c2:
            p_val = st.selectbox(
                "限定時段",
                ["不限", "0:早晨", "1:下午", "2:傍晚", "3:深夜"],
                index=(e_cond.get("period", -1) + 1),
            )
        with c3:
            t_day = st.number_input("限定天數 (day)", value=e_cond.get("day", 0))

    # 對話清單
    st.subheader("💬 對話列表 (多組將隨機抽取一組顯示)")
    init_dialogs = curr.get("dialogues", [{"speaker": "", "text": ""}])
    num_d = st.number_input("對話組數", min_value=1, value=len(init_dialogs))
    dialogues_list = []
    for i in range(int(num_d)):
        d_curr = (
            init_dialogs[i]
            if i < len(init_dialogs)
            else {"speaker": "", "text": ""}
        )
        col1, col2 = st.columns([1, 3])
        with col1:
            spk = st.text_input(
                f"發言者 #{i+1}", value=d_curr.get("speaker", ""), key=f"spk_{i}"
            )
        with col2:
            txt = st.text_input(
                f"內容 #{i+1}", value=d_curr.get("text", ""), key=f"txt_{
