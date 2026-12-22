import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="RAG_Shield",
    page_icon="🛡️",
    layout="wide"
)

# Initialize session state
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

st.title("🛡️ RAG_Shield")
st.subheader("Secure Multi-Tenant RAG System")

st.divider()

# Login page
if not st.session_state["logged_in"]:

    st.header("Login")

    with st.form("login_form", clear_on_submit=True):

        username = st.text_input("Username")

        password = st.text_input(
            "Password",
            type="password"
        )

        login_button = st.form_submit_button("Login")

        if login_button:
            if not username or not password:
                st.error("Please enter username and password.")

            else:
                try:
                    response = requests.get(
                        f"{API_URL}/me",
                        auth=(username, password),
                        timeout=10
                    )

                    if response.status_code == 200:
                        user = response.json()

                        st.session_state["logged_in"] = True
                        st.session_state["username"] = user["username"]
                        st.session_state["tenant_id"] = user["tenant_id"]
                        st.session_state["role"] = user["role"]
                        st.session_state["password"] = password

                        st.rerun()

                    elif response.status_code == 401:
                        st.error("Invalid username or password.")

                    else:
                        st.error("Authentication failed.")

                except requests.exceptions.RequestException:
                    st.error("Unable to connect to backend.")

# Dashboard after login
else:

    st.success("Login successful!")

    st.header(
        f"Welcome, {st.session_state['username']}!"
    )

    st.write("Tenant:", st.session_state["tenant_id"])
    st.write("Role:", st.session_state["role"])

    st.button("Test Session")
    