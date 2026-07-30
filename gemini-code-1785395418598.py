Python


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

    # 對話清單 (修正剛才斷掉的部分)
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
                f"內容 #{i+1}", value=d_curr.get("text", ""), key=f"txt_{i}"
            )
        dialogues_list.append({"speaker": spk, "text": txt})

    # 選項設定
    st.subheader("🔘 選項按鈕設定")
    init_choices = curr.get("choices", [])
    num_c = st.number_input(
        "選項數量", min_value=0, max_value=5, value=len(init_choices)
    )
    choices_list = []

    for idx in range(int(num_c)):
        with st.expander(f"👉 選項 #{idx+1} 設定", expanded=True):
            c_curr = init_choices[idx] if idx < len(init_choices) else {}
            c_txt = st.text_input(
                f"按鈕文字 #{idx+1}", value=c_curr.get("text", ""), key=f"ct_{idx}"
            )
            c_nxt = st.text_input(
                f"跳轉 ID (填 AUTO 自動計算) #{idx+1}",
                value=c_curr.get("next_node", "AUTO"),
                key=f"cn_{idx}",
            )

            eff = c_curr.get("effects", {})
            st.markdown("---")

            # 1. 時間與進度調整
            st.write("▼ **時間與推進設定**")
            tc1, tc2, tc3, tc4 = st.columns(4)
            with tc1:
                chg_time = st.number_input(
                    "消耗時段數",
                    min_value=0,
                    value=eff.get("advance_time", 0),
                    key=f"ctime_{idx}",
                )
            with tc2:
                chg_seq = st.number_input(
                    "Seq 推進增加", value=eff.get("seq_add", 0), key=f"cseq_{idx}"
                )
            with tc3:
                set_day = st.number_input(
                    "直接指定到第 # 天 (0代表不變)",
                    min_value=0,
                    value=eff.get("set_day", 0),
                    key=f"sday_{idx}",
                )
            with tc4:
                set_period_opt = st.selectbox(
                    "直接指定到特定時段",
                    ["不變更", "0: 早晨", "1: 下午", "2: 傍晚", "3: 深夜"],
                    index=(
                        eff.get("set_period", -1) + 1
                        if "set_period" in eff
                        else 0
                    ),
                    key=f"speriod_{idx}",
                )

            # 2. 屬性變動
            st.write("▼ **屬性變動**")
            sc1, sc2, sc3 = st.columns(3)
            with sc1:
                chg_love = st.number_input(
                    "愛意變動",
                    value=eff.get("stats", {}).get("love", 0),
                    key=f"clove_{idx}",
                )
            with sc2:
                chg_sanity = st.number_input(
                    "理智變動",
                    value=eff.get("stats", {}).get("sanity", 0),
                    key=f"csanity_{idx}",
                )
            with sc3:
                chg_madness = st.number_input(
                    "瘋狂變動",
                    value=eff.get("stats", {}).get("madness", 0),
                    key=f"cmadness_{idx}",
                )

            # 3. 標籤觸發
            st.write("▼ **觸發/獲得標籤 (Flags)**")
            f1, f2, f3 = st.columns(3)
            curr_f = eff.get("flags", {})
            with f1:
                fp = st.checkbox(
                    "獲得【石榴】", value=curr_f.get("pomegranate", False), key=f"fp_{idx}"
                )
                fs = st.checkbox(
                    "獲得【安眠藥】",
                    value=curr_f.get("sleeping_pill", False),
                    key=f"fs_{idx}",
                )
            with f2:
                fk = st.checkbox(
                    "觸發【殺害】", value=curr_f.get("kill", False), key=f"fk_{idx}"
                )
                fg = st.checkbox(
                    "發現【大門】", value=curr_f.get("gate", False), key=f"fg_{idx}"
                )
            with f3:
                fpo = st.checkbox(
                    "觸發【報警】", value=curr_f.get("police", False), key=f"fpo_{idx}"
                )
                fd = st.checkbox(
                    "寫過【日記】", value=curr_f.get("diary", False), key=f"fd_{idx}"
                )

            # 組合選項物件
            c_obj = {"text": c_txt, "next_node": c_nxt}
            effects_obj = {}

            if chg_time > 0:
                effects_obj["advance_time"] = int(chg_time)
            if chg_seq != 0:
                effects_obj["seq_add"] = int(chg_seq)
            if set_day > 0:
                effects_obj["set_day"] = int(set_day)
            if set_period_opt != "不變更":
                effects_obj["set_period"] = int(set_period_opt.split(":")[0])

            stats_obj = {}
            if chg_love != 0:
                stats_obj["love"] = int(chg_love)
            if chg_sanity != 0:
                stats_obj["sanity"] = int(chg_sanity)
            if chg_madness != 0:
                stats_obj["madness"] = int(chg_madness)
            if stats_obj:
                effects_obj["stats"] = stats_obj

            flags_obj = {}
            if fp:
                flags_obj["pomegranate"] = True
            if fs:
                flags_obj["sleeping_pill"] = True
            if fk:
                flags_obj["kill"] = True
            if fg:
                flags_obj["gate"] = True
            if fpo:
                flags_obj["police"] = True
            if fd:
                flags_obj["diary"] = True
            if flags_obj:
                effects_obj["flags"] = flags_obj

            if effects_obj:
                c_obj["effects"] = effects_obj
            choices_list.append(c_obj)

    st.divider()

    # 儲存邏輯
    if st.button("💾 儲存節點至劇本庫", type="primary"):
        if not node_id:
            st.error("請輸入【節點唯一識別碼 (Node ID)】！")
        else:
            clean_dialogues = [
                d for d in dialogues_list if d.get("speaker") or d.get("text")
            ]
            node_payload = {
                "dialogues": clean_dialogues,
                "choices": choices_list,
            }

            e_obj = {}
            if t_seq > 0:
                e_obj["target_seq"] = int(t_seq)
            if p_val != "不限":
                e_obj["period"] = int(p_val.split(":")[0])
            if t_day > 0:
                e_obj["day"] = int(t_day)
            if e_obj:
                node_payload["entry_conditions"] = e_obj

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
            with st.expander(
                f"📍 節點 ID: **{nid}** (對話: {len(ndata.get('dialogues', []))} 組 /"
                f" 選項: {len(ndata.get('choices', []))} 個)"
            ):
                st.json(ndata)

# ==========================================
# 功能 3：匯出 JSON
# ==========================================
elif menu_choice == "💾 匯出 JSON":
    st.subheader("💾 JSON 數據全覽")
    st.json(st.session_state.story_data)
