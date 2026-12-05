
import streamlit as st
from agent import SmartServeAgent
from database import init_database

st.set_page_config(
    page_title="SmartServe AI",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="collapsed"
)


@st.cache_resource
def setup_database():
    init_database()
    return True


setup_database()


# ===================================
# Modern Black & Gold Design
# ===================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&display=swap');

.stApp {
    background: #101010;
    color: #FFFFFF;
}

[data-testid="stMainBlockContainer"] {
    max-width: 950px;
    padding-top: 3rem;
    padding-bottom: 6rem;
}

[data-testid="stHeader"] {
    background: #101010;
}

[data-testid="stSidebar"] {
    background: #191919;
    border-right: 1px solid #333333;
}

h1, h2, h3, h4, p, li, label, textarea {
    font-family: 'Cairo', Tahoma, Arial, sans-serif !important;
}

h1, h2, h3 {
    color: #FFFFFF !important;
}

p, li {
    color: #FFFFFF;
    font-size: 17px !important;
    line-height: 1.9 !important;
}

.brand {
    text-align: center;
    padding: 15px 0 25px;
}

.logo {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 76px;
    height: 76px;
    border-radius: 24px;
    background: linear-gradient(
        135deg, #F4D77B, #C69B30
    );
    font-size: 38px;
    box-shadow: 0 10px 35px #D4AF3722;
}

.brand h1 {
    font-size: 42px;
    font-weight: 800;
    margin: 12px 0 0;
    letter-spacing: -1px;
}

.brand span {
    color: #E5BD55;
}

.brand p {
    color: #B5B5B5 !important;
    font-size: 16px !important;
}

.welcome {
    text-align: center;
    direction: rtl;
    margin: 12px 0 25px;
}

.welcome h2 {
    font-size: 28px;
    font-weight: 700;
}

.welcome p {
    color: #B5B5B5 !important;
}

.section-label {
    direction: rtl;
    text-align: right;
    color: #B5B5B5;
    font-family: 'Cairo', Tahoma, Arial, sans-serif;
    font-size: 15px;
    margin: 20px 0 12px;
}

.stButton > button {
    background: #202020;
    border: 1px solid #383838;
    border-radius: 16px;
    color: #FFFFFF;
    min-height: 82px;
    padding: 14px;
    transition: 0.2s ease;
}

.stButton > button p {
    color: #FFFFFF !important;
    font-weight: 600;
    font-size: 17px !important;
}

.stButton > button:hover {
    background: #2A251B;
    border-color: #E5BD55;
    color: #E5BD55;
}

.stButton > button:hover p {
    color: #E5BD55 !important;
}

.stButton > button[kind="primary"] {
    background: #E5BD55;
    border-color: #E5BD55;
}

.stButton > button[kind="primary"] p {
    color: #111111 !important;
    font-weight: 800;
}

[data-testid="stChatMessage"] {
    background: #202020;
    border: 1px solid #303030;
    border-radius: 18px;
    padding: 18px;
    margin-bottom: 14px;
}

[data-testid="stChatMessage"]:has(
    [data-testid="stChatMessageAvatarUser"]
) {
    background: #332B19;
    border: 1px solid #705C30;
}

[data-testid="stChatMessageContent"] {
    direction: rtl;
    text-align: right;
}

[data-testid="stChatMessageContent"] p,
[data-testid="stChatMessageContent"] li {
    direction: rtl;
    text-align: right;
    font-size: 18px !important;
    line-height: 1.9 !important;
    color: #FFFFFF !important;
}

[data-testid="stChatMessageContent"] ul,
[data-testid="stChatMessageContent"] ol {
    direction: rtl;
    padding-right: 25px;
    padding-left: 0;
}

[data-testid="stChatInput"] {
    border: 1px solid #6A5931;
    border-radius: 20px;
}

[data-testid="stChatInput"] textarea {
    direction: rtl;
    text-align: right;
    background: #222222 !important;
    color: #FFFFFF !important;
    font-size: 18px !important;
    padding: 12px !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #B5B5B5 !important;
}

[data-testid="stBottomBlockContainer"] {
    background: #101010;
}

.divider {
    height: 1px;
    background: #333333;
    margin: 28px 0;
}

.status {
    color: #E5BD55;
    background: #252117;
    padding: 8px 16px;
    border: 1px solid #504427;
    border-radius: 50px;
    display: inline-block;
    font-family: 'Cairo', Tahoma, Arial, sans-serif;
    font-size: 13px;
}

.footer {
    text-align: center;
    color: #999999;
    font-size: 12px;
    padding: 20px;
}

</style>
""", unsafe_allow_html=True)


# ===================================
# Conversation State
# ===================================

WELCOME = (
    "أهلاً وسهلاً بك! 👋\n\n"
    "أنا مساعدك الذكي في SmartServe AI. "
    "كيف يمكنني مساعدتك اليوم؟"
)

if "agent" not in st.session_state:
    st.session_state.agent = SmartServeAgent()

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": WELCOME
        }
    ]


# ===================================
# Sidebar
# ===================================

with st.sidebar:

    st.title("SmartServe AI")

    st.caption("مساعدك الذكي لخدمة العملاء")

    if st.button(
        "＋ محادثة جديدة",
        use_container_width=True
    ):
        st.session_state.agent = SmartServeAgent()
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": WELCOME
            }
        ]
        st.rerun()

    st.divider()

    st.markdown("### كيف نساعدك؟")

    st.markdown("""
    - حجز المواعيد وتعديلها
    - متابعة حالة الطلبات
    - الاستفسار عن الأسعار
    - تقديم الشكاوى
    - طلب التواصل مع موظف
    """)

    st.divider()

    st.markdown("### عن النظام")

    st.caption("AI Model: Gemini 3.5 Flash Lite")
    st.caption("Database: SQLite")
    st.caption("Function Calling Enabled")

    st.info(
        "بيئة تجريبية: الإشعارات وطلبات "
        "التواصل مع الموظفين تتم محاكاتها."
    )


# ===================================
# Header
# ===================================

st.markdown("""
<div class="brand">
    <div class="logo">🤖</div>
    <h1>SmartServe <span>AI</span></h1>
    <p>Intelligent Customer Service</p>
    <div class="status">
        ● مساعد ذكي لخدمتك
    </div>
</div>

<div class="welcome">
    <h2>كيف يمكننا مساعدتك اليوم؟</h2>
    <p>
        اختر إحدى الخدمات أو اكتب رسالتك
        للمساعد الذكي مباشرةً
    </p>
</div>
""", unsafe_allow_html=True)


# ===================================
# Quick Services
# ===================================

selected_message = None

st.markdown(
    '<div class="section-label">الخدمات السريعة</div>',
    unsafe_allow_html=True
)

col1, col2 = st.columns(2)

with col1:

    if st.button(
        "📅  حجز موعد",
        use_container_width=True
    ):
        selected_message = "بدي أحجز موعد"

    if st.button(
        "💳  الخدمات والأسعار",
        use_container_width=True
    ):
        selected_message = "شو الخدمات والأسعار المتوفرة؟"

    if st.button(
        "📝  تعديل أو إلغاء موعد",
        use_container_width=True
    ):
        selected_message = "بدي أعدل أو ألغي موعدي"

with col2:

    if st.button(
        "📦  متابعة الطلبات",
        use_container_width=True
    ):
        selected_message = "وين وصل طلبي؟"

    if st.button(
        "💬  تقديم شكوى",
        use_container_width=True
    ):
        selected_message = "بدي أقدم شكوى"

    if st.button(
        "🎧  التواصل مع موظف",
        use_container_width=True
    ):
        selected_message = "بدي أحكي مع موظف"


st.markdown(
    '<div class="divider"></div>',
    unsafe_allow_html=True
)

st.markdown("### 💬 المحادثة")


# ===================================
# Chat History
# ===================================

for message in st.session_state.messages:

    avatar = (
        "🤖"
        if message["role"] == "assistant"
        else "👤"
    )

    with st.chat_message(
        message["role"],
        avatar=avatar
    ):
        st.markdown(message["content"])


# ===================================
# Confirmation
# ===================================

if st.session_state.agent.pending:

    st.warning(
        "يرجى مراجعة تفاصيل العملية قبل تأكيدها."
    )

    confirm_col, cancel_col = st.columns(2)

    with confirm_col:
        if st.button(
            "✓ تأكيد العملية",
            type="primary",
            use_container_width=True
        ):
            selected_message = "تأكيد"

    with cancel_col:
        if st.button(
            "✕ تراجع",
            use_container_width=True
        ):
            selected_message = "تراجع"


# ===================================
# Chat Input
# ===================================

user_input = st.chat_input(
    "اكتب رسالتك هنا..."
)

message = user_input or selected_message


# ===================================
# Process Message
# ===================================

if message:

    st.session_state.messages.append({
        "role": "user",
        "content": message
    })

    with st.chat_message("user", avatar="👤"):
        st.markdown(message)

    with st.chat_message("assistant", avatar="🤖"):

        with st.spinner("جاري معالجة طلبك..."):

            try:
                answer = st.session_state.agent.ask(message)

            except Exception as e:
                print("Agent Error:", e)

                answer = (
                    "عذراً، حدث خطأ أثناء معالجة طلبك. "
                    "يرجى المحاولة مرة أخرى."
                )

        st.markdown(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

    st.rerun()


st.markdown("""
<div class="footer">
    SmartServe AI · Powered by Gemini
    <br>
    AI Automation & Tool Calling
</div>
""", unsafe_allow_html=True)
