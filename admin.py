
import os
import hmac 
import logging
import streamlit as st
from dotenv import load_dotenv
from database import init_database
from tools import query, execute

load_dotenv()
logging.basicConfig(
    level=print,
    format="%(asctime)s - %(message)s"
)
st.set_page_config(
    page_title="SmartServe Admin",
    page_icon="🔐",
    layout="wide"
)

st.markdown("""
<style>

.stApp {
    background: #101010;
    color: #FFFFFF;
}

h1, h2, h3 {
    color: #E5BD55 !important;
}

p, label {
    color: #FFFFFF !important;
    font-size: 17px !important;
}

.stButton > button {
    background: #E5BD55;
    border: none;
    border-radius: 12px;
    min-height: 45px;
    width: 100%;
}

.stButton > button p {
    color: #111111 !important;
    font-weight: bold;
}

[data-testid="stMetric"] {
    background: #202020;
    border: 1px solid #51452C;
    padding: 20px;
    border-radius: 15px;
}

</style>
""", unsafe_allow_html=True)


# ===================================
# Employee Authentication
# ===================================

if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False

admin_password = os.getenv("ADMIN_PASSWORD")

if not admin_password:
    st.error("Admin password is not configured.")
    st.stop()

if not st.session_state.admin_logged_in:

    st.title("🔐 SmartServe Admin")
    st.subheader("Employee Login")

    password = st.text_input(
        "كلمة مرور الموظف",
        type="password"
    )

    if st.button("تسجيل الدخول"):

        if hmac.compare_digest(password, admin_password):
            st.session_state.admin_logged_in = True
            st.rerun()
        else:
            st.error("كلمة المرور غير صحيحة.")

    st.stop()


# ===================================
# Dashboard
# ===================================

init_database()

st.title("✦ SmartServe Admin Dashboard")

st.caption("Employee Management System")

if st.button("تسجيل الخروج"):
    st.session_state.admin_logged_in = False
    st.rerun()

st.divider()

customers = query("SELECT * FROM customers")
orders = query("SELECT * FROM orders")
appointments = query("SELECT * FROM appointments")
tickets = query("SELECT * FROM tickets")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Customers", len(customers))
c2.metric("Orders", len(orders))
c3.metric("Appointments", len(appointments))
c4.metric("Complaints", len(tickets))

st.divider()


# ===================================
# Employee Order Update
# ===================================


def update_order_status(order_id, status):

    if not st.session_state.admin_logged_in:
        return False

    allowed = [
        "Pending",
        "In Progress",
        "Completed",
        "Cancelled"
    ]

    if status not in allowed:
        return False

    existing = query(
        "SELECT order_id FROM orders WHERE order_id=?",
        (order_id,)
    )

    if not existing:
        return False

    print(
        "TOOL CALL: update_order_status | order_id=%s | status=%s",
        order_id, status
    )

    execute(
        "UPDATE orders SET status=? WHERE order_id=?",
        (status, order_id)
    )

    print(
        "RESULT: Order %s updated successfully to %s",
        order_id, status
    )

    return True

    


# ===================================
# Dashboard Tabs
# ===================================

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📦 Orders",
    "📅 Appointments",
    "👥 Customers",
    "💬 Complaints",
    "🎧 Support",
    "🔔 Notifications"
])


with tab1:

    st.subheader("إدارة الطلبات")

    st.dataframe(
        orders,
        use_container_width=True,
        hide_index=True
    )

    order_id = st.selectbox(
        "اختر رقم الطلب",
        [order["order_id"] for order in orders]
    )

    new_status = st.selectbox(
        "الحالة الجديدة",
        [
            "Pending",
            "In Progress",
            "Completed",
            "Cancelled"
        ]
    )

    if st.button("تحديث حالة الطلب"):

        if update_order_status(order_id, new_status):
            st.success("تم تحديث حالة الطلب بنجاح.")
            st.dataframe(
                query("SELECT * FROM orders"),
                use_container_width=True,
                hide_index=True
            )

        else:
            st.error("تعذر تحديث حالة الطلب.")


with tab2:

    st.subheader("إدارة الحجوزات")

    st.dataframe(
        appointments,
        use_container_width=True,
        hide_index=True
    )


with tab3:

    st.subheader("بيانات العملاء")

    st.dataframe(
        customers,
        use_container_width=True,
        hide_index=True
    )


with tab4:

    st.subheader("شكاوى العملاء")

    st.dataframe(
        tickets,
        use_container_width=True,
        hide_index=True
    )


with tab5:

    st.subheader("طلبات التواصل مع الموظفين")

    st.dataframe(
        query("SELECT * FROM handoffs"),
        use_container_width=True,
        hide_index=True
    )


with tab6:

    st.subheader("سجل الإشعارات التجريبية")

    st.dataframe(
        query("SELECT * FROM notifications"),
        use_container_width=True,
        hide_index=True
    )

st.divider()

st.caption("SmartServe AI — Authorized Staff Only")
