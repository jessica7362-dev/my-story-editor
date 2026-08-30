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


# 載入劇本資料
if "story_data" not in st.session_state:
    st.session_state.story_data = load_story()

# 防錯：若故事庫為空，自動初始化預設的 'start' 節點
if not st.session_state.story_data or "start" not in st.session_state.story_data:
    st.session_state.story_data["start"] = {
        "dialogues": [{"speaker": "旁白", "text": "遊戲開始了..."}],
        "choices": [{"text": "繼續往前走", "next_node": "AUTO"}],
    }
    save_story(st.session_state.story_data)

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
    node_keys = list(st.session_state.story_data.keys())
    existing_nodes = ["start"] + [k for k in node_keys if k != "start"] + ["-- 建立新節點 --"]

    selected_node = st.selectbox("選擇節點：", existing_nodes, index=0)

    # 取得當前節點資料
    curr = (
        st.session_state.story_data.get(selected_node, {})
        if selected_node != "-- 建立新節點 --"
        else {}
    )

    init_node_id = selected_node if selected_node != "-- 建立新節點 --" else ""
    node_id = st.text_input(
        "1. 節點唯一識別碼 (Node ID)：",
        value=init_node_id,
        placeholder="例如: start, day1_idle 或 search_bed",
        key=f"node_id_{selected_node}"
    )

    # 進入條件
    with st.expander("🎯 設定自動跳轉進入條件 (entry_conditions)"):
        e_cond = curr.get("entry_conditions", {})
        c1, c2, c3 = st.columns(3)
        with c1:
            t_seq = st.number_input(
                "限定順序 (target_seq)", value=e_cond.get("target_seq", 0), key=f"t_seq_{selected_node}"
            )
        with c2:
            p_val = st.selectbox(
                "限定時段",
                ["不限", "0:早晨", "1:下午", "2:傍晚", "3:深夜"],
                index=(e_cond.get("period", -1) + 1),
                key=f"p_val_{selected_node}"
            )
        with c3:
            t_day = st.number_input("限定天數 (day)", value=e_cond.get("day", 0), key=f"t_day_{selected_node}")

    # ------------------------------------------
    # 對話清單區塊 (增加防護與自動補底邏輯)
    # ------------------------------------------
    st.subheader("💬 對話列表")
    
    # 確保抓出的對話至少有一筆，避免空的導致引擎崩潰
    init_dialogs = curr.get("dialogues", [])
    if not init_dialogs:
        init_dialogs = [{"speaker": "旁白", "text": "（請在此輸入對話內容）"}]

    num_d = st.number_input(
        "對話組數", min_value=1, value=len(init_dialogs), key=f"num_d_{selected_node}"
    )
    
    dialogues_list = []

    for i in range(int(num_d)):
        # 若該索引超過原有的對話，自動補上一筆預設結構
        if i < len(init_dialogs):
            d_curr = init_dialogs[i]
        else:
            d_curr = {"speaker": "", "text": ""}

        d_key_prefix = f"d_{selected_node}_{i}"

        with st.expander(f"💬 對話組 #{i+1}", expanded=True):
            col1, col2 = st.columns([1, 3])
            with col1:
                spk = st.text_input(
                    f"發言者 #{i+1}", 
                    value=d_curr.get("speaker", ""), 
                    key=f"{d_key_prefix}_spk"
                )
            with col2:
                txt = st.text_input(
                    f"內容 #{i+1}", 
                    value=d_curr.get("text", ""), 
                    key=f"{d_key_prefix}_txt"
                )

            st.write("🔒 **對話觸發條件 (需滿足才顯示)**")
            d_cond = d_curr.get("conditions", {})

            dc1, dc2 = st.columns(2)
            with dc1:
                d_day = st.number_input(
                    "限定天數 (0不限)", value=d_cond.get("day", 0), key=f"{d_key_prefix}_day"
                )
            with dc2:
                d_period_opt = st.selectbox(
                    "限定時段",
                    ["不限", "0:早晨", "1:下午", "2:傍晚", "3:深夜"],
                    index=(d_cond.get("period", -1) + 1),
                    key=f"{d_key_prefix}_p",
                )

            st.caption("▼ 最低屬性需求 (Min Stats)")
            dm1, dm2, dm3 = st.columns(3)
            with dm1:
                d_min_love = st.number_input(
                    "最低愛意",
                    value=d_cond.get("min_stats", {}).get("love", 0),
                    key=f"{d_key_prefix}_mlove",
                )
            with dm2:
                d_min_sanity = st.number_input(
                    "最低理智",
                    value=d_cond.get("min_stats", {}).get("sanity", 0),
                    key=f"{d_key_prefix}_msan",
                )
            with dm3:
                d_min_madness = st.number_input(
                    "最低瘋狂",
                    value=d_cond.get("min_stats", {}).get("madness", 0),
                    key=f"{d_key_prefix}_mmad",
                )

            st.caption("▼ 最高屬性上限 (Max Stats, 0代表不限制)")
            dx1, dx2, dx3 = st.columns(3)
            with dx1:
                d_max_love = st.number_input(
                    "最高愛意上限",
                    value=d_cond.get("max_stats", {}).get("love", 0),
                    key=f"{d_key_prefix}_xlove",
                )
            with dx2:
                d_max_sanity = st.number_input(
                    "最高理智上限",
                    value=d_cond.get("max_stats", {}).get("sanity", 0),
                    key=f"{d_key_prefix}_xsan",
                )
            with dx3:
                d_max_madness = st.number_input(
                    "最高瘋狂上限",
                    value=d_cond.get("max_stats", {}).get("madness", 0),
                    key=f"{d_key_prefix}_xmad",
                )

            # 組裝對話物件
            d_obj = {"speaker": spk, "text": txt}
            cond_obj = {}
            if d_day > 0:
                cond_obj["day"] = int(d_day)
            if d_period_opt != "不限":
                cond_obj["period"] = int(d_period_opt.split(":")[0])

            d_min_obj = {}
            if d_min_love > 0:
                d_min_obj["love"] = int(d_min_love)
            if d_min_sanity > 0:
                d_min_obj["sanity"] = int(d_min_sanity)
            if d_min_madness > 0:
                d_min_obj["madness"] = int(d_min_madness)
            if d_min_obj:
                cond_obj["min_stats"] = d_min_obj

            d_max_obj = {}
            if d_max_love > 0:
                d_max_obj["love"] = int(d_max_love)
            if d_max_sanity > 0:
                d_max_sanity["sanity"] = int(d_max_sanity)
            if d_max_madness > 0:
                d_max_madness["madness"] = int(d_max_madness)
            if d_max_obj:
                cond_obj["max_stats"] = d_max_obj

            if cond_obj:
                d_obj["conditions"] = cond_obj
            
            dialogues_list.append(d_obj)

    # ------------------------------------------
    # 選項設定
    # ------------------------------------------
    st.subheader("🔘 選項按鈕設定")
    init_choices = curr.get("choices", [])
    num_c = st.number_input(
        "選項數量", min_value=0, max_value=5, value=len(init_choices), key=f"num_c_{selected_node}"
    )
    choices_list = []

    for idx in range(int(num_c)):
        c_key_prefix = f"c_{selected_node}_{idx}"
        with st.expander(f"👉 選項 #{idx+1} 設定", expanded=True):
            c_curr = init_choices[idx] if idx < len(init_choices) else {}

            bc1, bc2 = st.columns([2, 2])
            with bc1:
                c_txt = st.text_input(
                    f"按鈕文字 #{idx+1}",
                    value=c_curr.get("text", ""),
                    key=f"{c_key_prefix}_txt",
                )
            with bc2:
                c_nxt = st.text_input(
                    f"跳轉 ID (填 AUTO 自動計算) #{idx+1}",
                    value=c_curr.get("next_node", "AUTO"),
                    key=f"{c_key_prefix}_nxt",
                )

            st.markdown("---")
            st.write("🏆 **結局設定**")
            ec1, ec2 = st.columns([1, 3])
            with ec1:
                is_end = st.checkbox(
                    "通往結局",
                    value=c_curr.get("is_ending", False),
                    key=f"{c_key_prefix}_isend",
                )
            with ec2:
                ending_id = st.text_input(
                    "結局代碼 (Ending ID)",
                    value=c_curr.get("ending_id", ""),
                    key=f"{c_key_prefix}_endid",
                    placeholder="例如: BAD_END_01 或 TRUE_END",
                )

            st.markdown("---")
            st.write("🔒 **選項顯示條件 (Conditions)**")
            cond_data = c_curr.get("conditions", {})
            cc1, cc2 = st.columns(2)
            with cc1:
                c_day = st.number_input(
                    "限定天數 (0不限)",
                    value=cond_data.get("day", 0),
                    key=f"{c_key_prefix}_cday",
                )
            with cc2:
                c_period_opt = st.selectbox(
                    "限定時段",
                    ["不限", "0:早晨", "1:下午", "2:傍晚", "3:深夜"],
                    index=(cond_data.get("period", -1) + 1),
                    key=f"{c_key_prefix}_cp",
                )

            st.caption("▼ 最低屬性需求 (Min Stats)")
            cm1, cm2, cm3 = st.columns(3)
            with cm1:
                c_min_love = st.number_input(
                    "最低愛意需求",
                    value=cond_data.get("min_stats", {}).get("love", 0),
                    key=f"{c_key_prefix}_cmlove",
                )
            with cm2:
                c_min_sanity = st.number_input(
                    "最低理智需求",
                    value=cond_data.get("min_stats", {}).get("sanity", 0),
                    key=f"{c_key_prefix}_cmsan",
                )
            with cm3:
                c_min_madness = st.number_input(
                    "最低瘋狂需求",
                    value=cond_data.get("min_stats", {}).get("madness", 0),
                    key=f"{c_key_prefix}_cmmad",
                )

            st.caption("▼ 最高屬性上限 (Max Stats, 0代表不限制)")
            cx1, cx2, cx3 = st.columns(3)
            with cx1:
                c_max_love = st.number_input(
                    "最高愛意上限",
                    value=cond_data.get("max_stats", {}).get("love", 0),
                    key=f"{c_key_prefix}_cxlove",
                )
            with cx2:
                c_max_sanity = st.number_input(
                    "最高理智上限",
                    value=cond_data.get("max_stats", {}).get("sanity", 0),
                    key=f"{c_key_prefix}_cxsan",
                )
            with cx3:
                c_max_madness = st.number_input(
                    "最高瘋狂上限",
                    value=cond_data.get("max_stats", {}).get("madness", 0),
                    key=f"{c_key_prefix}_cxmad",
                )

            st.caption("▼ 需求標籤 (Flags)")
            cf1, cf2, cf3 = st.columns(3)
            f_cond = cond_data.get("flags", {})
            with cf1:
                req_knife = st.checkbox(
                    "需擁有【刀】",
                    value=f_cond.get("knife", False),
                    key=f"{c_key_prefix}_reqk",
                )
                req_pill = st.checkbox(
                    "需擁有【安眠藥】",
                    value=f_cond.get("sleeping_pill", False),
                    key=f"{c_key_prefix}_reqsp",
                )
            with cf2:
                req_kill = st.checkbox(
                    "需觸發【殺害】",
                    value=f_cond.get("kill", False),
                    key=f"{c_key_prefix}_reqkl",
                )
                req_gate = st.checkbox(
                    "需發現【大門】",
                    value=f_cond.get("gate", False),
                    key=f"{c_key_prefix}_reqgt",
                )
            with cf3:
                req_police = st.checkbox(
                    "需觸發【報警】",
                    value=f_cond.get("police", False),
                    key=f"{c_key_prefix}_reqpo",
                )
                req_diary = st.checkbox(
                    "需寫過【日記】",
                    value=f_cond.get("diary", False),
                    key=f"{c_key_prefix}_reqdi",
                )

            eff = c_curr.get("effects", {})
            st.markdown("---")
            st.write("▼ **時間與推進設定**")
            tc1, tc2, tc3, tc4 = st.columns(4)
            with tc1:
                chg_time = st.number_input(
                    "消耗時段數",
                    min_value=0,
                    value=eff.get("advance_time", 0),
                    key=f"{c_key_prefix}_ctime",
                )
            with tc2:
                chg_seq = st.number_input(
                    "Seq 推進增加", value=eff.get("seq_add", 0), key=f"{c_key_prefix}_cseq"
                )
            with tc3:
                set_day = st.number_input(
                    "直接指定到第 # 天",
                    min_value=0,
                    value=eff.get("set_day", 0),
                    key=f"{c_key_prefix}_sday",
                )
            with tc4:
                set_period_opt = st.selectbox(
                    "直接指定特定時段",
                    ["不變更", "0: 早晨", "1: 下午", "2: 傍晚", "3: 深夜"],
                    index=(
                        eff.get("set_period", -1) + 1
                        if "set_period" in eff
                        else 0
                    ),
                    key=f"{c_key_prefix}_speriod",
                )

            st.write("▼ **屬性變動 (愛意 / 理智 / 瘋狂)**")
            sc1, sc2, sc3 = st.columns(3)
            with sc1:
                chg_love = st.number_input(
                    "愛意變動",
                    value=eff.get("stats", {}).get("love", 0),
                    key=f"{c_key_prefix}_clove",
                )
            with sc2:
                chg_sanity = st.number_input(
                    "理智變動",
                    value=eff.get("stats", {}).get("sanity", 0),
                    key=f"{c_key_prefix}_csanity",
                )
            with sc3:
                chg_madness = st.number_input(
                    "瘋狂變動",
                    value=eff.get("stats", {}).get("madness", 0),
                    key=f"{c_key_prefix}_cmadness",
                )

            st.write("▼ **獲得/觸發標籤 (Flags)**")
            f1, f2, f3, f4 = st.columns(4)
            curr_f = eff.get("flags", {})
            with f1:
                fp = st.checkbox(
                    "獲得【石榴】",
                    value=curr_f.get("pomegranate", False),
                    key=f"{c_key_prefix}_fp",
                )
                fs = st.checkbox(
                    "獲得【安眠藥】",
                    value=curr_f.get("sleeping_pill", False),
                    key=f"{c_key_prefix}_fs",
                )
            with f2:
                fk = st.checkbox(
                    "觸發【殺害】",
                    value=curr_f.get("kill", False),
                    key=f"{c_key_prefix}_fk",
                )
                fg = st.checkbox(
                    "發現【大門】",
                    value=curr_f.get("gate", False),
                    key=f"{c_key_prefix}_fg",
                )
            with f3:
                fpo = st.checkbox(
                    "觸發【報警】",
                    value=curr_f.get("police", False),
                    key=f"{c_key_prefix}_fpo",
                )
                fd = st.checkbox(
                    "寫過【日記】",
                    value=curr_f.get("diary", False),
                    key=f"{c_key_prefix}_fd",
                )
            with f4:
                fkn = st.checkbox(
                    "獲得【刀】",
                    value=curr_f.get("knife", False),
                    key=f"{c_key_prefix}_fkn",
                )

            c_obj = {"text": c_txt, "next_node": c_nxt}
            if is_end:
                c_obj["is_ending"] = True
                c_obj["ending_id"] = ending_id

            c_cond_obj = {}
            if c_day > 0:
                c_cond_obj["day"] = int(c_day)
            if c_period_opt != "不限":
                c_cond_obj["period"] = int(c_period_opt.split(":")[0])

            min_stats = {}
            if c_min_love > 0:
                min_stats["love"] = int(c_min_love)
            if c_min_sanity > 0:
                min_stats["sanity"] = int(c_min_sanity)
            if c_min_madness > 0:
                min_stats["madness"] = int(c_min_madness)
            if min_stats:
                c_cond_obj["min_stats"] = min_stats

            max_stats = {}
            if c_max_love > 0:
                max_stats["love"] = int(c_max_love)
            if c_max_sanity > 0:
                max_stats["sanity"] = int(c_max_sanity)
            if c_max_madness > 0:
                max_stats["madness"] = int(c_max_madness)
            if max_stats:
                c_cond_obj["max_stats"] = max_stats

            req_flags = {}
            if req_knife:
                req_flags["knife"] = True
            if req_pill:
                req_flags["sleeping_pill"] = True
            if req_kill:
                req_flags["kill"] = True
            if req_gate:
                req_flags["gate"] = True
            if req_police:
                req_flags["police"] = True
            if req_diary:
                req_flags["diary"] = True
            if req_flags:
                c_cond_obj["flags"] = req_flags

            if c_cond_obj:
                c_obj["conditions"] = c_cond_obj

            effects_obj = {}
            if chg_time > 0:
                effects_obj["advance_time"] = int(chg_time)
            if chg_seq != 0:
                effects_obj["seq_add"] = int(chg_seq)
            if set_day > 0:
                effects_obj["set_day"] = int(set_day)
            if set_period_opt != "不變更":
                effects_obj["set_period"] = int(
                    set_period_opt.split(":")[0]
                )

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
            if fkn:
                flags_obj["knife"] = True
            if flags_obj:
                effects_obj["flags"] = flags_obj

            if effects_obj:
                c_obj["effects"] = effects_obj
            choices_list.append(c_obj)

    st.divider()

    # 儲存邏輯 (過濾並確保有內容)
    if st.button("💾 儲存節點至劇本庫", type="primary"):
        if not node_id:
            st.error("請輸入【節點唯一識別碼 (Node ID)】！")
        else:
            # 只保留填有文字或發言者的對話
            clean_dialogues = [
                d for d in dialogues_list if d.get("speaker") or d.get("text")
            ]
            
            # 安全防護：如果使用者留空，提供預設值防止 JSON 產生空的對話陣列
            if not clean_dialogues:
                clean_dialogues = [{"speaker": "旁白", "text": "..."}]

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
            st.success(f"🎉 節點 `{node_id}` 儲存成功！已防止空對話錯誤。")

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
