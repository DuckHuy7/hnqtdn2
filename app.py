import os
import re
import html
import time
import streamlit as st
from dotenv import load_dotenv
from office_3d import render_3d_office
from local_doc_tool import LocalDocumentSearchTool

load_dotenv()

st.set_page_config(
    page_title="NEXUS AI | 3D Autonomous Marketing Office",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', 'Segoe UI', sans-serif;
    }

    .stApp {
        background:
            radial-gradient(circle at 10% 15%, rgba(30, 64, 173, 0.18), transparent 40%),
            radial-gradient(circle at 90% 20%, rgba(239, 68, 68, 0.16), transparent 40%),
            #0b1120;
        color: #f8fafc;
    }

    .block-container {
        padding-top: 1.35rem !important;
        padding-bottom: 2.2rem !important;
        padding-left: 1.4rem !important;
        padding-right: 1.4rem !important;
        max-width: 1440px !important;
    }

    .nexus-hero {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 14px;
        background: linear-gradient(135deg, rgba(15, 23, 42, 0.92), rgba(17, 24, 39, 0.88));
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 18px;
        padding: 16px 22px;
        margin-bottom: 16px;
        box-shadow: 0 14px 34px rgba(0, 0, 0, 0.35);
    }
    .nexus-title {
        font-size: 1.35rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        background: linear-gradient(90deg, #38bdf8, #818cf8, #c084fc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }
    .nexus-sub {
        font-size: 0.86rem;
        color: #94a3b8;
        margin-top: 4px;
    }
    .nexus-chips {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
    }
    .nexus-chip {
        padding: 6px 12px;
        border-radius: 999px;
        font-size: 0.76rem;
        font-weight: 700;
        border: 1px solid rgba(148, 163, 184, 0.22);
        background: rgba(30, 41, 59, 0.72);
        color: #e2e8f0;
    }
    .nexus-chip.ok {
        border-color: rgba(16, 185, 129, 0.45);
        background: rgba(16, 185, 129, 0.14);
        color: #6ee7b7;
    }
    .nexus-chip.warn {
        border-color: rgba(245, 158, 11, 0.45);
        background: rgba(245, 158, 11, 0.14);
        color: #fcd34d;
    }

    .section-card-head {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 10px;
    }
    .section-heading {
        font-size: 1.05rem;
        font-weight: 800;
        color: #f8fafc;
        margin: 0;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    .section-badge {
        font-size: 0.72rem;
        font-weight: 700;
        padding: 3px 9px;
        border-radius: 999px;
        background: rgba(56, 189, 248, 0.14);
        border: 1px solid rgba(56, 189, 248, 0.35);
        color: #7dd3fc;
    }

    [data-testid="stForm"] {
        background: rgba(15, 23, 42, 0.78);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 16px;
        padding: 16px 18px;
        box-shadow: 0 10px 26px rgba(0, 0, 0, 0.25);
    }

    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #2563eb 0%, #4f46e5 55%, #7c3aed 100%);
        border: 1px solid rgba(129, 140, 248, 0.45);
        border-radius: 11px;
        font-weight: 800;
        font-size: 0.95rem;
        padding: 0.62rem 1.15rem;
        color: #ffffff;
        box-shadow: 0 8px 22px rgba(59, 130, 246, 0.35);
        transition: transform 0.15s ease, box-shadow 0.2s ease;
    }
    div.stButton > button[kind="primary"]:hover {
        transform: translateY(-1px);
        box-shadow: 0 12px 26px rgba(79, 70, 229, 0.48);
    }
    div.stButton > button[kind="secondary"] {
        background: rgba(30, 41, 59, 0.85);
        border: 1px solid rgba(148, 163, 184, 0.25);
        border-radius: 11px;
        color: #e2e8f0;
        font-weight: 600;
    }

    .ig-thread {
        display: flex;
        flex-direction: column;
        gap: 6px;
        padding: 4px 2px;
    }
    .ig-msg-row {
        display: flex;
        flex-direction: column;
        animation: bubblePop 0.22s ease-out;
    }
    @keyframes bubblePop {
        from { opacity: 0; transform: translateY(6px) scale(0.98); }
        to { opacity: 1; transform: translateY(0) scale(1); }
    }
    .ig-msg-row.ai { align-items: flex-start; }
    .ig-msg-row.user { align-items: flex-end; }
    .ig-sender {
        font-size: 10.5px;
        font-weight: 600;
        color: #94a3b8;
        margin: 2px 6px;
    }
    .ig-reply-tag {
        font-size: 10.5px;
        color: #94a3b8;
        margin: 0 6px 2px 6px;
        display: flex;
        align-items: center;
        gap: 4px;
    }
    .ig-quote-box {
        max-width: 78%;
        font-size: 11px;
        color: #cbd5e1;
        background: rgba(51, 65, 85, 0.55);
        border-left: 3px solid #38bdf8;
        padding: 5px 10px;
        border-radius: 12px 12px 12px 4px;
        margin-bottom: -4px;
        opacity: 0.9;
    }
    .ig-msg-row.user .ig-quote-box {
        border-left: none;
        border-right: 3px solid #a855f7;
        border-radius: 12px 12px 4px 12px;
    }
    .ig-bubble {
        max-width: 80%;
        padding: 9px 14px;
        font-size: 13px;
        line-height: 1.45;
        word-wrap: break-word;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.22);
    }
    .ig-msg-row.ai .ig-bubble {
        background: #262936;
        color: #f8fafc;
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 18px 18px 18px 5px;
    }
    .ig-msg-row.ai.seq-mid .ig-bubble { border-radius: 6px 18px 18px 6px; }
    .ig-msg-row.ai.seq-end .ig-bubble { border-radius: 6px 18px 18px 18px; }
    .ig-msg-row.user .ig-bubble {
        background: linear-gradient(135deg, #0084ff 0%, #6366f1 55%, #a855f7 100%);
        color: #ffffff;
        border-radius: 18px 18px 5px 18px;
    }
    .ig-typing {
        display: inline-flex;
        align-items: center;
        gap: 5px;
        background: #262936;
        border: 1px solid rgba(148, 163, 184, 0.2);
        padding: 9px 14px;
        border-radius: 18px 18px 18px 5px;
        color: #94a3b8;
        font-size: 12px;
    }
    .ig-dot {
        width: 6px; height: 6px; border-radius: 50%;
        background: #38bdf8;
        animation: typingBlink 1.1s infinite ease-in-out;
    }
    .ig-dot:nth-child(2) { animation-delay: 0.2s; }
    .ig-dot:nth-child(3) { animation-delay: 0.4s; }
    @keyframes typingBlink {
        0%, 80%, 100% { opacity: 0.25; transform: scale(0.85); }
        40% { opacity: 1; transform: scale(1.15); }
    }

    [data-testid="stMetric"] {
        background: rgba(15, 23, 42, 0.82);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 14px;
        padding: 12px 16px;
    }
    [data-testid="stMetricLabel"] { color: #94a3b8 !important; font-weight: 600; }
    [data-testid="stMetricValue"] { color: #f8fafc !important; font-weight: 800; }
    hr { border-color: rgba(148, 163, 184, 0.15) !important; margin: 1.2rem 0 !important; }
</style>
""", unsafe_allow_html=True)

STAFF_PROFILES = [
    {"person_name": "Trần Minh Anh",   "dept_name": "Account Director",          "role_en": "Client Lead",         "color": 0x2563eb, "task": "Chuẩn hóa Brief & tra cứu tiêu chuẩn Google"},
    {"person_name": "Lê Hoàng Nam",    "dept_name": "Market Research",           "role_en": "Research Lead",       "color": 0x0891b2, "task": "Tra cứu số liệu thị trường & insight trên Google"},
    {"person_name": "Vũ Thảo Vy",      "dept_name": "Competitor Intel",          "role_en": "Intel Analyst",       "color": 0x0284c7, "task": "Phân tích đối thủ thực tế & tìm Content Gap"},
    {"person_name": "Nguyễn Quốc Bảo", "dept_name": "Content Strategy",          "role_en": "Chief Strategist",    "color": 0x4f46e5, "task": "Xây dựng trục chiến lược & lộ trình tuần"},
    {"person_name": "Phạm Thu Hà",     "dept_name": "Media Planning",            "role_en": "Media Lead",          "color": 0x6366f1, "task": "Phân bổ ngân sách & dự toán KPI theo benchmark"},
    {"person_name": "Ngô Tuấn Kiệt",   "dept_name": "Consumer Insights",         "role_en": "Insight Specialist",  "color": 0x0ea5e9, "task": "Bóc tách insight & nỗi đau khách hàng"},
    {"person_name": "Trịnh Mỹ Duyên",  "dept_name": "Trend Radar",               "role_en": "Trend Researcher",    "color": 0x06b6d4, "task": "Quét chủ đề nóng & xu hướng Google 2026"},
    {"person_name": "Đinh Quang Hải",  "dept_name": "Campaign Architect",        "role_en": "Campaign Planner",    "color": 0x3b82f6, "task": "Thiết kế khung chiến dịch đa giai đoạn"},
    {"person_name": "Lý Bảo Châu",     "dept_name": "Audience Profiling",        "role_en": "Persona Analyst",     "color": 0x1d4ed8, "task": "Phác họa chân dung khách hàng mục tiêu"},
    {"person_name": "Đặng Gia Huy",    "dept_name": "Senior Copywriting",        "role_en": "Lead Copywriter",     "color": 0x7c3aed, "task": "Chấp bút bài viết chuyển đổi & 3 Hook"},
    {"person_name": "Hoàng Mai Linh",  "dept_name": "Art & Visual Design",       "role_en": "Art Director",        "color": 0x9333ea, "task": "Thiết kế hệ màu, bố cục UI & hình ảnh mới"},
    {"person_name": "Phan Văn Long",   "dept_name": "Short-Form Video",          "role_en": "Video Scripter",      "color": 0xa855f7, "task": "Xây dựng kịch bản TikTok & Reels"},
    {"person_name": "Võ Ngọc Anh",     "dept_name": "Brand Storytelling",        "role_en": "Storyteller",         "color": 0x8b5cf6, "task": "Kể chuyện thương hiệu"},
    {"person_name": "Đoàn Minh Nhật",  "dept_name": "UI / Banner Visuals",       "role_en": "Visual Designer",     "color": 0xc026d3, "task": "Định hướng màu sắc & bố cục wireframe"},
    {"person_name": "Hồ Thanh Thảo",   "dept_name": "Social Ad Copy",            "role_en": "Ad Copywriter",       "color": 0x7e22ce, "task": "Viết biến thể quảng cáo A/B Testing"},
    {"person_name": "Dương Hoàng Phúc","dept_name": "Motion & 3D Concept",       "role_en": "3D Concept Artist",   "color": 0x6d28d9, "task": "Lên ý tưởng chuyển động & minh họa"},
    {"person_name": "Bùi Lan Phương",  "dept_name": "Email & CRM Copy",          "role_en": "CRM Specialist",      "color": 0x5b21b6, "task": "Soạn chuỗi thông điệp chăm sóc khách"},
    {"person_name": "Tô Đức Minh",     "dept_name": "Creative QA",               "role_en": "Creative Reviewer",   "color": 0x4c1d95, "task": "Rà soát nhịp điệu & sức hút nội dung"},
    {"person_name": "Bùi Đức Thành",   "dept_name": "SEO & Search Growth",       "role_en": "SEO Specialist",      "color": 0x059669, "task": "Tra từ khóa thực tế trên Google & SEO"},
    {"person_name": "Đỗ Khánh Ly",     "dept_name": "Legal & Compliance",        "role_en": "Compliance Officer",  "color": 0xd97706, "task": "Kiểm tra chính sách quảng cáo & Brand Kit"},
    {"person_name": "Mai Hữu Nghĩa",   "dept_name": "Social Seeding",            "role_en": "Growth Seeder",       "color": 0x10b981, "task": "Lập kịch bản seeding & tăng thảo luận"},
    {"person_name": "Lâm Thùy Trang",  "dept_name": "Hashtag & Distribution",    "role_en": "Distribution Lead",   "color": 0x047857, "task": "Phân phối nội dung & bộ hashtag"},
    {"person_name": "Chu Trọng Nhân",  "dept_name": "Analytics & Tracking",      "role_en": "Data Analyst",        "color": 0x0d9488, "task": "Thiết lập chỉ số đo lường hiệu quả"},
    {"person_name": "Kiều Thanh Tâm",  "dept_name": "Brand Safety Audit",        "role_en": "Brand Auditor",       "color": 0xb45309, "task": "Đối chiếu chuẩn nhận diện thương hiệu"},
    {"person_name": "Phùng Gia Bảo",   "dept_name": "Conversion Funnel",         "role_en": "CRO Specialist",      "color": 0x0f766e, "task": "Tối ưu CTA & phễu chuyển đổi Lead"},
    {"person_name": "Hà Minh Châu",    "dept_name": "Executive Secretary",       "role_en": "Operations Lead",     "color": 0xe11d48, "task": "Tổng hợp báo cáo & kiểm tra định dạng"},
    {"person_name": "Nguyễn Việt Hùng","dept_name": "Managing Director (CEO)",   "role_en": "Chief Executive",     "color": 0xdc2626, "task": "Nghiệm thu hồ sơ, đối chiếu cải tiến & xuất Word"}
]


def build_agents_state(
    active_step: int,
    is_completed: bool = False,
    completed_steps: set | list | None = None,
    parallel_mode: bool = False,
    is_meeting: bool = False,
):
    done_set = set(completed_steps or [])
    states = []
    for idx, staff in enumerate(STAFF_PROFILES):
        if is_meeting:
            state, label, short = "DISCUSSING", "Đang họp tại Phòng họp bàn nâng cấp", "Họp bàn"
        elif is_completed:
            state, label, short = "DONE", "Đã nâng cấp & hoàn tất", "Xong"
        elif idx in done_set:
            state, label, short = "DONE", "Đã hoàn thành phần nâng cấp", "Hoàn tất"
        elif parallel_mode and idx != active_step:
            state, label, short = "WORKING", "Đang tra cứu Google & triển khai tại bàn", "Đang làm"
        elif idx == active_step:
            state, label, short = "WORKING", "Đang tổng hợp & đối chiếu nâng cấp", "Tổng hợp"
        elif active_step < 0 and not done_set:
            state, label, short = "IDLE", "Sẵn sàng chạy độc lập", "Sẵn sàng"
        else:
            state, label, short = "DISCUSSING", "Đang đồng bộ dữ liệu", "Đồng bộ"

        states.append({
            "person_name": staff["person_name"],
            "dept_name": staff["dept_name"],
            "role_en": staff["role_en"],
            "color": staff["color"],
            "state": state,
            "status_label": label,
            "short_status": short,
            "current_task": staff["task"],
        })
    return states


def _split_into_sentence_bubbles(raw_text: str, max_bubbles: int = 4) -> list[str]:
    cleaned = raw_text.replace("\r\n", "\n").strip()
    if not cleaned:
        return []

    sentences: list[str] = []
    for line in cleaned.splitlines():
        line = re.sub(r"^(?:[-*•]+|\d+[.)])\s*", "", line.strip()).strip()
        if not line:
            continue
        parts = re.split(r"(?<=[.!?…])\s+", line)
        for p in parts:
            p = p.strip()
            if p:
                sentences.append(p)

    final_bubbles: list[str] = []
    pending = ""
    for s in sentences:
        if pending:
            final_bubbles.append(f"{pending} {s}")
            pending = ""
        elif len(s) < 8:
            pending = s
        else:
            final_bubbles.append(s)
    if pending:
        if final_bubbles:
            final_bubbles[-1] = f"{final_bubbles[-1]} {pending}"
        else:
            final_bubbles.append(pending)

    return final_bubbles[:max_bubbles] if final_bubbles else [cleaned[:180]]


def _call_llm_reply(
    system_prompt: str,
    history: list[dict],
    user_message: str,
    reply_to: dict | None = None,
) -> list[str]:
    chat_style_rule = (
        " QUY TẮC BẮT BUỘC: Nhắn tin tự nhiên như trên Messenger/Instagram. "
        "Chỉ trả lời từ 2 đến 4 câu ngắn gọn, mỗi câu xuống dòng riêng, "
        "TUYỆT ĐỐI KHÔNG dùng đánh số (1, 2, 3), KHÔNG gạch đầu dòng, KHÔNG viết thành đoạn dài."
    )
    full_system = system_prompt + chat_style_rule

    target_msg = user_message
    if reply_to and reply_to.get("text"):
        target_msg = f"[Trả lời tin nhắn: \"{reply_to['text']}\"]\n{user_message}"

    gemini_key = os.getenv("GEMINI_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")
    err_gemini = "Chưa có GEMINI_API_KEY"
    raw_reply = ""

    if gemini_key:
        try:
            from google import genai
            client = genai.Client(api_key=gemini_key)
            convo_lines = [f"SYSTEM: {full_system}\n"]
            for m in history[-10:]:
                convo_lines.append(f"{m['sender']}: {m['text']}")
            convo_lines.append(f"USER: {target_msg}")
            resp = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents="\n".join(convo_lines)
            )
            if resp and resp.text:
                raw_reply = resp.text.strip()
        except Exception as e:
            err_gemini = str(e)

    if not raw_reply and openai_key:
        try:
            from openai import OpenAI
            oai = OpenAI(api_key=openai_key)
            messages = [{"role": "system", "content": full_system}]
            for m in history[-10:]:
                role = "assistant" if m["role"] == "assistant" else "user"
                messages.append({"role": role, "content": f"[{m['sender']}]: {m['text']}"})
            messages.append({"role": "user", "content": target_msg})
            resp = oai.responses.create(model="gpt-6.2-astra", input=messages)
            if getattr(resp, "output_text", None):
                raw_reply = resp.output_text.strip()
        except Exception as e:
            return [f"⚠️ Không thể gọi AI chat ({err_gemini} | {e})."]

    if not raw_reply:
        return [f"⚠️ Chưa cấu hình API key khả dụng ({err_gemini})."]

    return _split_into_sentence_bubbles(raw_reply, max_bubbles=4)


def _render_chat_bubbles_html(messages: list[dict], typing_sender: str | None = None) -> str:
    blocks = ['<div class="ig-thread">']
    for i, msg in enumerate(messages):
        is_ai = msg["role"] == "assistant"
        row_cls = "ai" if is_ai else "user"

        prev_same = i > 0 and messages[i - 1]["role"] == msg["role"]
        next_same = i < len(messages) - 1 and messages[i + 1]["role"] == msg["role"]

        seq_cls = ""
        if is_ai and prev_same and next_same:
            seq_cls = "seq-mid"
        elif is_ai and prev_same and not next_same:
            seq_cls = "seq-end"

        sender_html = ""
        if not prev_same:
            sender_html = f'<div class="ig-sender">{html.escape(msg["sender"])}</div>'

        quote_html = ""
        if msg.get("reply_to"):
            rep_label = html.escape(msg.get("reply_to_label", "Đã trả lời"))
            rep_text = html.escape(msg["reply_to"])
            quote_html = (
                f'<div class="ig-reply-tag">↩ {rep_label}</div>'
                f'<div class="ig-quote-box">{rep_text}</div>'
            )

        safe_text = html.escape(msg["text"])
        blocks.append(
            f'<div class="ig-msg-row {row_cls} {seq_cls}">'
            f'{sender_html}'
            f'{quote_html}'
            f'<div class="ig-bubble">{safe_text}</div>'
            f'</div>'
        )

    if typing_sender:
        blocks.append(
            f'<div class="ig-msg-row ai">'
            f'<div class="ig-sender">{html.escape(typing_sender)} đang nhập...</div>'
            f'<div class="ig-typing"><span class="ig-dot"></span><span class="ig-dot"></span><span class="ig-dot"></span></div>'
            f'</div>'
        )

    blocks.append("</div>")
    return "".join(blocks)


def _execute_agency_pipeline(
    brief: dict,
    use_web_search: bool,
    office_placeholder,
    client_feedback: str = "",
    previous_delivery: str = "",
):
    """Chạy hoặc họp bàn chuyên sâu (0 nháy màn hình) & nâng cấp toàn bộ 27 nhân sự."""
    from crew_engine import run_marketing_agency

    doc_tool = LocalDocumentSearchTool()
    found_docs = doc_tool._run(query=brief["topic"], max_files=3)
    enriched_topic = f"{brief['topic']}\n\n[Tài liệu nội bộ tự tìm được]:\n{found_docs[:1500]}"

    is_rev = bool(client_feedback.strip())
    next_rev_num = (st.session_state.get("revision_count", 0) + 1) if is_rev else 0

    status_label = (
        f"🤝 Khách góp ý — Toàn bộ 27 nhân sự đang họp bàn chuyên sâu nâng cấp REV #{next_rev_num}..."
        if is_rev
        else "🏢 Các vị trí đang tra cứu Google trực tiếp & tổng hợp kết quả..."
    )
    status_box = st.status(status_label, expanded=True)
    completed_tracker = {"steps": set(), "parallel": True, "meeting": False}

    def update_3d_live(payload):
        if isinstance(payload, dict):
            mode = payload.get("mode")
            completed_tracker["steps"] = set(payload.get("completed_steps", []))
            if mode == "meeting_sequence":
                turns = payload.get("meeting_turns", [])
                turn_ms = payload.get("turn_duration_ms", 3200)
                completed_tracker["meeting"] = True
                completed_tracker["parallel"] = False
                st.session_state["is_meeting"] = True
                st.session_state["is_completed"] = False

                status_box.write("🚶 **27 nhân sự đang tập hợp vào Phòng họp để bàn kỹ phương án nâng cấp...**")
                for idx_t, t in enumerate(turns, start=1):
                    status_box.write(f"💬 **[Lượt họp {idx_t}/{len(turns)}] {t.get('speaker_name')} ({t.get('role')}):** “{t.get('speech')}”")

                with office_placeholder.container():
                    render_3d_office(
                        build_agents_state(
                            0,
                            is_completed=False,
                            is_meeting=True,
                        ),
                        active_index=0,
                        current_client_brief=brief,
                        height=660,
                        is_meeting=True,
                        meeting_turns=turns,
                        turn_duration_ms=turn_ms,
                    )
                return

            elif mode == "parallel":
                completed_tracker["meeting"] = False
                completed_tracker["parallel"] = True
                st.session_state["is_meeting"] = False
                st.session_state["active_step"] = payload.get("last_done_step", 0)
                st.session_state["is_completed"] = False
                status_box.write(
                    f"⚡ Đã họp xong & quay về bàn! Các phòng ban đang tra cứu Google & nâng cấp REV #{next_rev_num} ({len(completed_tracker['steps'])} nhánh đã xong)..."
                    if is_rev
                    else f"⚡ Các vị trí đang tra cứu Google trực tiếp & tổng hợp ({len(completed_tracker['steps'])} nhánh đã xong)..."
                )
            elif mode == "synthesizing":
                completed_tracker["meeting"] = False
                completed_tracker["parallel"] = False
                st.session_state["is_meeting"] = False
                st.session_state["active_step"] = payload.get("active_step", 26)
                st.session_state["is_completed"] = False
                status_box.write("🧩 CEO đang tổng hợp bản nâng cấp, lập Bảng Đối Chiếu Cải Tiến & dựng ảnh UI mới...")
            elif mode == "completed":
                completed_tracker["meeting"] = False
                completed_tracker["parallel"] = False
                st.session_state["is_meeting"] = False
                st.session_state["active_step"] = len(STAFF_PROFILES) - 1
                st.session_state["is_completed"] = True
                status_box.write("✅ Đã bàn giao phiên bản báo cáo & hình ảnh UI nâng cấp hoàn chỉnh!")

        with office_placeholder.container():
            render_3d_office(
                build_agents_state(
                    st.session_state["active_step"],
                    st.session_state["is_completed"],
                    completed_steps=completed_tracker["steps"],
                    parallel_mode=completed_tracker["parallel"],
                    is_meeting=False,
                ),
                active_index=st.session_state["active_step"],
                current_client_brief=brief,
                height=660,
                is_meeting=False,
            )

    try:
        outputs, md_path, docx_path, metrics = run_marketing_agency(
            topic=enriched_topic,
            platform=brief["platform"],
            target_audience=brief["target_audience"],
            goal=brief["goal"],
            budget_vnd=brief["budget_vnd"],
            use_web_search=use_web_search,
            step_callback=update_3d_live,
            client_feedback=client_feedback,
            previous_delivery=previous_delivery,
            revision_num=next_rev_num,
        )
        st.session_state["latest_outputs"] = outputs
        st.session_state["latest_md"] = md_path
        st.session_state["latest_docx"] = docx_path
        st.session_state["latest_metrics"] = metrics
        if is_rev:
            st.session_state["revision_count"] = next_rev_num
        status_box.update(
            label=f"✅ Hoàn tất bản nâng cấp REV #{next_rev_num} trong {metrics['elapsed_seconds']}s!" if is_rev else f"✅ Hoàn tất trong {metrics['elapsed_seconds']}s!",
            state="complete",
            expanded=False,
        )
        return True
    except Exception as e:
        st.session_state["is_meeting"] = False
        status_box.update(label="❌ Lỗi vận hành", state="error")
        st.error(f"Chi tiết lỗi: {str(e)}")
        return False


if "active_step" not in st.session_state:
    st.session_state["active_step"] = -1
if "is_completed" not in st.session_state:
    st.session_state["is_completed"] = False
if "is_meeting" not in st.session_state:
    st.session_state["is_meeting"] = False
if "revision_count" not in st.session_state:
    st.session_state["revision_count"] = 0
if "feedback_history" not in st.session_state:
    st.session_state["feedback_history"] = []
if "custom_brief" not in st.session_state:
    st.session_state["custom_brief"] = {
        "client": "Dự án của tôi",
        "topic": "",
        "platform": "Facebook Fanpage",
        "target_audience": "Khách hàng doanh nghiệp / người tiêu dùng mục tiêu",
        "goal": "Tăng chuyển đổi & thu hút khách hàng tiềm năng",
        "budget_vnd": 15000000,
        "budget_str": "15,000,000 VNĐ"
    }
if "chat_mode" not in st.session_state:
    st.session_state["chat_mode"] = "Mình giả lập làm khách hàng"
if "chat_messages" not in st.session_state:
    st.session_state["chat_messages"] = []
if "reply_target" not in st.session_state:
    st.session_state["reply_target"] = None

gemini_ok = bool(os.getenv("GEMINI_API_KEY"))
openai_ok = bool(os.getenv("OPENAI_API_KEY"))
tavily_ok = bool(os.getenv("TAVILY_API_KEY"))
google_search_ready = gemini_ok or tavily_ok

with st.sidebar:
    st.markdown("### ⚡ NEXUS AI COMMAND")
    if gemini_ok:
        st.success("🟢 Gemini 3.5 Flash Lite + Google Live Search: Online")
    else:
        st.error("🔴 Thiếu GEMINI_API_KEY")

    if openai_ok:
        st.success("🟢 OpenAI GPT-6.2 Astra: Online")
    else:
        st.info("⚪ OpenAI: Chưa có Key")

    if tavily_ok:
        st.success("🟢 Tavily Deep Search: Online")
    else:
        st.info("🔵 Google Search Grounding: Bật sẵn qua Gemini")

    use_web_search = st.toggle(
        "Tra cứu Google trực tiếp (Không giới hạn)",
        value=google_search_ready,
        disabled=not google_search_ready,
    )

gem_cls = "ok" if gemini_ok else "warn"
oai_cls = "ok" if openai_ok else ""
web_cls = "ok" if google_search_ready else "warn"
st.markdown(f"""
<div class="nexus-hero">
    <div>
        <h1 class="nexus-title">NEXUS AI • AUTONOMOUS 3D MARKETING AGENCY</h1>
        <div class="nexus-sub">27 nhân sự • Tra cứu Google trực tiếp • Họp bàn mượt mà 0 nháy hình • Nâng cấp sâu nội dung &amp; ảnh UI</div>
    </div>
    <div class="nexus-chips">
        <span class="nexus-chip {gem_cls}">Gemini: {"Online" if gemini_ok else "Chưa có Key"}</span>
        <span class="nexus-chip {oai_cls}">OpenAI: {"Sẵn sàng" if openai_ok else "Dự phòng"}</span>
        <span class="nexus-chip {web_cls}">Google Live Search: {"Bật" if google_search_ready else "Tắt"}</span>
    </div>
</div>
""", unsafe_allow_html=True)

office_placeholder = st.empty()
with office_placeholder.container():
    render_3d_office(
        build_agents_state(
            st.session_state["active_step"],
            st.session_state["is_completed"],
            is_meeting=False,
        ),
        active_index=st.session_state["active_step"],
        current_client_brief=st.session_state["custom_brief"],
        height=660,
        is_meeting=False,
    )

st.divider()

col_brief, col_chat = st.columns([1.15, 1.0], gap="large")

with col_brief:
    st.markdown("""
    <div class="section-card-head">
        <h3 class="section-heading">📝 Tự Nhập Liệu Brief Chiến Dịch</h3>
        <span class="section-badge">MANUAL INTAKE</span>
    </div>
    """, unsafe_allow_html=True)

    with st.form("manual_brief_form"):
        client_name = st.text_input("Tên khách hàng / dự án", value=st.session_state["custom_brief"]["client"])
        topic_val = st.text_area(
            "Chủ đề / Sản phẩm / Yêu cầu chi tiết",
            value=st.session_state["custom_brief"]["topic"],
            placeholder="Mô tả sản phẩm, dịch vụ, thông điệp trọng tâm hoặc yêu cầu bạn muốn team AI tự triển khai...",
            height=105
        )
        f_col1, f_col2 = st.columns(2)
        with f_col1:
            platform_val = st.text_input("Kênh triển khai", value=st.session_state["custom_brief"]["platform"])
            budget_val = st.number_input(
                "Ngân sách (VNĐ)",
                min_value=1000000,
                max_value=5000000000,
                step=1000000,
                value=int(st.session_state["custom_brief"]["budget_vnd"])
            )
        with f_col2:
            audience_val = st.text_input("Khách hàng mục tiêu", value=st.session_state["custom_brief"]["target_audience"])
            goal_val = st.text_input("Mục tiêu chính", value=st.session_state["custom_brief"]["goal"])

        b1, b2 = st.columns([1, 1.45])
        save_brief = b1.form_submit_button("💾 Lưu Brief", use_container_width=True)
        run_now = b2.form_submit_button("🚀 Lưu & Chạy Ngay", type="primary", use_container_width=True)

    if save_brief or run_now:
        if not topic_val.strip():
            st.warning("Vui lòng nhập nội dung ở mục **Chủ đề / Sản phẩm / Yêu cầu chi tiết** trước.")
        else:
            st.session_state["custom_brief"] = {
                "client": client_name.strip() or "Dự án của tôi",
                "topic": topic_val.strip(),
                "platform": platform_val.strip() or "Facebook Fanpage",
                "target_audience": audience_val.strip() or "Khách hàng mục tiêu",
                "goal": goal_val.strip() or "Tăng chuyển đổi",
                "budget_vnd": int(budget_val),
                "budget_str": f"{int(budget_val):,} VNĐ"
            }
            st.session_state["feedback_history"] = []
            st.session_state["revision_count"] = 0
            st.success("✅ Đã cập nhật Brief mới!")

with col_chat:
    has_report = "latest_outputs" in st.session_state
    st.markdown(f"""
    <div class="section-card-head">
        <h3 class="section-heading">💬 Chat Box Phối Hợp &amp; Nghiệm Thu</h3>
        <span class="section-badge">{'FEEDBACK -> DEEP UPGRADE' if has_report else 'MESSENGER / IG REPLY'}</span>
    </div>
    """, unsafe_allow_html=True)

    with st.container(border=True):
        if has_report:
            st.info("📋 **Đã có báo cáo bàn giao!** Nhắn góp ý ở thanh chat dưới đáy màn hình — team sẽ vào Phòng họp bàn kỹ, tra thêm dữ liệu Google và nâng cấp toàn diện cả nội dung lẫn hình ảnh UI.")

        mode_choice = st.radio(
            "Chế độ đóng vai:",
            ["AI là khách hàng", "Mình giả lập làm khách hàng"],
            index=0 if st.session_state["chat_mode"] == "AI là khách hàng" else 1,
            horizontal=True
        )
        if mode_choice != st.session_state["chat_mode"]:
            st.session_state["chat_mode"] = mode_choice
            st.session_state["chat_messages"] = []
            st.session_state["reply_target"] = None
            st.rerun()

        if st.session_state["chat_mode"] == "AI là khách hàng":
            c_act1, c_act2 = st.columns([1.4, 1])
            if c_act1.button("✨ AI khách hàng mở lời", use_container_width=True):
                opening_bubbles = _call_llm_reply(
                    "Bạn đang đóng vai một khách hàng doanh nghiệp/cá nhân thật cần thuê agency marketing. Hãy mở lời ngắn gọn 2-3 câu tự nhiên về nhu cầu sản phẩm/dịch vụ và ngân sách.",
                    [],
                    "Hãy bắt đầu trao đổi với tư cách khách hàng."
                )
                for b_txt in opening_bubbles:
                    st.session_state["chat_messages"].append({
                        "role": "assistant",
                        "sender": "Khách hàng (AI)",
                        "text": b_txt,
                        "reply_to": None,
                        "reply_to_label": "",
                    })
                st.rerun()
            if c_act2.button("🗑️ Xóa chat", use_container_width=True):
                st.session_state["chat_messages"] = []
                st.session_state["reply_target"] = None
                st.rerun()
        else:
            if st.button("🗑️ Xóa lịch sử chat", use_container_width=True):
                st.session_state["chat_messages"] = []
                st.session_state["reply_target"] = None
                st.rerun()

        history_box = st.container(height=265)
        with history_box:
            chat_slot = st.empty()
            if not st.session_state["chat_messages"]:
                chat_slot.info(
                    "Nhắn góp ý chỉnh sửa báo cáo tại ô chat dưới cùng để team họp bàn và nâng cấp."
                    if has_report
                    else "Chưa có tin nhắn nào. Hãy bắt đầu hội thoại ở ô chat dưới đáy màn hình."
                )
            else:
                chat_slot.markdown(
                    _render_chat_bubbles_html(st.session_state["chat_messages"]),
                    unsafe_allow_html=True,
                )

        if st.session_state["chat_messages"] and st.button("📌 Chuyển đoạn chat vào Chủ đề Brief", use_container_width=True):
            combined = "\n".join(f"{m['sender']}: {m['text']}" for m in st.session_state["chat_messages"][-8:])
            st.session_state["custom_brief"]["topic"] = combined[:1200]
            st.rerun()

chat_prompt = st.chat_input(
    "Nhập góp ý báo cáo & hình ảnh UI (team sẽ họp bàn kỹ & nâng cấp vượt bậc bản mới)..."
    if "latest_outputs" in st.session_state
    else (
        "Nhắn tin với AI khách hàng..."
        if st.session_state["chat_mode"] == "AI là khách hàng"
        else "Nhập lời bạn giả lập làm khách hàng gửi cho Account AI..."
    )
)

if chat_prompt:
    user_rep = st.session_state.get("reply_target")
    is_client_ai_mode = st.session_state["chat_mode"] == "AI là khách hàng"
    has_report_now = "latest_outputs" in st.session_state

    user_sender = "Bạn (Khách hàng)" if (has_report_now or not is_client_ai_mode) else "Bạn (Agency)"
    ai_sender = "Account AI" if (has_report_now or not is_client_ai_mode) else "Khách hàng (AI)"

    st.session_state["chat_messages"].append({
        "role": "user",
        "sender": user_sender,
        "text": chat_prompt,
        "reply_to": user_rep["text"][:90] if user_rep else None,
        "reply_to_label": f"Bạn đã trả lời {user_rep['sender']}" if user_rep else "",
    })
    st.session_state["reply_target"] = None

    chat_slot.markdown(
        _render_chat_bubbles_html(st.session_state["chat_messages"], typing_sender=ai_sender),
        unsafe_allow_html=True,
    )

    if has_report_now:
        st.session_state["feedback_history"].append(chat_prompt.strip())
        all_feedback_str = " | ".join(
            f"(Góp ý #{i+1}): {fb}" for i, fb in enumerate(st.session_state["feedback_history"])
        )

        ack_replies = _call_llm_reply(
            "Bạn là Account Director. Khách hàng vừa góp ý báo cáo. Hãy ghi nhận ngắn gọn 2 câu và báo ngay sẽ họp toàn team 27 nhân sự để nâng cấp bản mới cả nội dung lẫn hình ảnh UI.",
            st.session_state["chat_messages"],
            chat_prompt,
        )
        for idx_b, sentence_txt in enumerate(ack_replies):
            st.session_state["chat_messages"].append({
                "role": "assistant",
                "sender": "Account AI",
                "text": sentence_txt,
                "reply_to": chat_prompt[:90] if idx_b == 0 else None,
                "reply_to_label": "Account AI đã trả lời bạn" if idx_b == 0 else "",
            })
            chat_slot.markdown(
                _render_chat_bubbles_html(st.session_state["chat_messages"]),
                unsafe_allow_html=True,
            )
            time.sleep(0.3)

        brief = st.session_state["custom_brief"]
        if not brief.get("topic"):
            brief["topic"] = chat_prompt
        prev_text = st.session_state["latest_outputs"].get("final_delivery", "")

        ok = _execute_agency_pipeline(
            brief=brief,
            use_web_search=use_web_search,
            office_placeholder=office_placeholder,
            client_feedback=all_feedback_str,
            previous_delivery=prev_text,
        )
        if ok:
            rev_done = st.session_state.get("revision_count", 1)
            st.session_state["chat_messages"].append({
                "role": "assistant",
                "sender": "Account AI",
                "text": f"Team đã họp bàn xong và hoàn thiện bản nâng cấp REV #{rev_done} (đã đổi mới cả giao diện UI và lập Bảng Đối Chiếu Bản Cũ vs Bản Mới ở đầu báo cáo), bạn xem thử nhé!",
                "reply_to": chat_prompt[:90],
                "reply_to_label": "Account AI đã trả lời bạn",
            })
        st.rerun()
    else:
        sys_prompt = (
            "Bạn đang đóng vai khách hàng thật trao đổi với agency marketing qua tin nhắn. Hãy trả lời tự nhiên từng câu ngắn gọn, đúng trọng tâm."
            if is_client_ai_mode
            else "Bạn là Account Director đại diện cho 27-agent AI marketing agency nhắn tin với khách hàng. Hãy phản hồi thân thiện, tự nhiên từng câu ngắn gọn để làm rõ nhu cầu."
        )
        replies = _call_llm_reply(
            sys_prompt,
            st.session_state["chat_messages"],
            chat_prompt,
            reply_to=user_rep,
        )
        for idx_b, sentence_txt in enumerate(replies):
            st.session_state["chat_messages"].append({
                "role": "assistant",
                "sender": ai_sender,
                "text": sentence_txt,
                "reply_to": chat_prompt[:90] if idx_b == 0 else None,
                "reply_to_label": f"{ai_sender} đã trả lời bạn" if idx_b == 0 else "",
            })
            is_last = idx_b == len(replies) - 1
            chat_slot.markdown(
                _render_chat_bubbles_html(
                    st.session_state["chat_messages"],
                    typing_sender=None if is_last else ai_sender,
                ),
                unsafe_allow_html=True,
            )
            if not is_last:
                time.sleep(0.45)
        st.rerun()

if run_now:
    brief = st.session_state["custom_brief"]
    if not brief["topic"]:
        st.error("Chủ đề chiến dịch đang trống.")
    elif not gemini_ok and not openai_ok:
        st.error("⚠️ Vui lòng cấu hình GEMINI_API_KEY hoặc OPENAI_API_KEY trong file .env.")
    else:
        _execute_agency_pipeline(
            brief=brief,
            use_web_search=use_web_search,
            office_placeholder=office_placeholder,
        )

if "latest_outputs" in st.session_state:
    res = st.session_state["latest_outputs"]
    m = st.session_state.get("latest_metrics", {})
    rev_num = st.session_state.get("revision_count", 0)
    ver_badge = f"UNIFIED DELIVERABLE • REV #{rev_num}" if rev_num > 0 else "UNIFIED DELIVERABLE • V1"

    st.divider()
    st.markdown(f"""
    <div class="section-card-head">
        <h3 class="section-heading">📊 Hồ Sơ Tổng Hợp &amp; Thống Nhất Chiến Dịch</h3>
        <span class="section-badge">{ver_badge}</span>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns([1, 1, 1, 1.25])
    c1.metric("⏱️ Thời gian xử lý", f"{m.get('elapsed_seconds', 0)} giây")
    c2.metric("📝 Tổng khối lượng", f"{m.get('total_words', 0):,} từ")
    c3.metric("🏛️ Quy mô 3D", "27 Nhân sự")
    with c4:
        docx_file = st.session_state.get("latest_docx")
        if docx_file and os.path.exists(docx_file):
            with open(docx_file, "rb") as f_docx:
                st.download_button(
                    "📄 Tải Hồ Sơ Word (.docx)",
                    data=f_docx.read(),
                    file_name=os.path.basename(docx_file),
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    type="primary",
                    use_container_width=True
                )

    tab_all, tab_meeting, tab_ui, tab_plan, tab_creative, tab_growth = st.tabs([
        "📌 Bản Thống Nhất Cuối",
        "🤝 Biên Bản Cuộc Họp",
        "🎨 Hình Ảnh UI",
        "📈 Thị Trường & Ngân Sách",
        "✍️ Nội Dung & Hình Ảnh",
        "🔎 SEO & Pháp Chế"
    ])
    with tab_all:
        st.markdown(res.get("final_delivery", ""))
    with tab_meeting:
        minutes = res.get("meeting_minutes", "")
        if minutes:
            st.markdown("### 📝 Biên Bản Họp Bàn Nâng Cấp Toàn Team\n\n" + minutes)
        else:
            st.info("Chưa có phiên họp chỉnh sửa nào (bản V1 chạy trực tiếp từ Brief ban đầu).")
    with tab_ui:
        ui_list = res.get("ui_images", [])
        if ui_list:
            for item in ui_list:
                if os.path.exists(item.get("path", "")):
                    st.image(item["path"], caption=f"{item['title']} — {item['caption']}", use_container_width=True)
        else:
            st.info("Chưa có ảnh UI nào được tạo ở lần chạy này.")
    with tab_plan:
        st.markdown(res.get("account_brief", ""))
        st.markdown(res.get("market_research", ""))
        st.markdown(res.get("competitor", ""))
        st.markdown(res.get("strategy", ""))
        st.markdown(res.get("media_plan", ""))
    with tab_creative:
        st.markdown(res.get("copywriting", ""))
        st.markdown(res.get("art_design", ""))
    with tab_growth:
        st.markdown(res.get("seo_growth", ""))
        st.markdown(res.get("compliance", ""))