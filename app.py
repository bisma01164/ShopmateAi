import streamlit as st
from database import init_db, get_connection
from agent import chat_with_agent

init_db()
st.set_page_config(page_title="ShopMate AI", layout="wide")
st.title("🛍️ ShopMate AI - Inventory & Order Agent")

# Sidebar - Dashboard
st.sidebar.header("📊 Dashboard")
conn = get_connection()
products = conn.execute("SELECT * FROM products").fetchall()
orders = conn.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
conn.close()

st.sidebar.subheader("Products & Stock")
for p in products:
    st.sidebar.write(f"{p['name']} - {p['price']} PKR | Stock: {p['stock']}")

st.sidebar.subheader("Recent Orders")
if orders:
    for o in orders[:5]:
        st.sidebar.write(f"Order #{o['id']} - {o['customer_name']} - {o['total']} PKR - {o['status']}")
else:
    st.sidebar.write("No orders yet.")

# Chat
if "messages" not in st.session_state:
    st.session_state.messages = []
if "logs" not in st.session_state:
    st.session_state.logs = []

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.write(m["content"])

if prompt := st.chat_input("Ask about stock, order status, return policy..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    history = [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages[:-1]]
    reply, tool_logs = chat_with_agent(prompt, history)

    with st.chat_message("assistant"):
        st.write(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})

    for log in tool_logs:
        st.session_state.logs.append(log)

# Logs - For Sir to check
st.divider()
st.subheader("🧾 Agent Logs - Tool Calls")
if st.session_state.logs:
    for log in st.session_state.logs:
        st.code(log)
else:
    st.write("No tool calls yet. Ask something!")