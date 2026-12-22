
import pandas as pd
import requests
import streamlit as st

from app.config import API_URL

st.set_page_config(
    page_title="RAG_Shield",
    page_icon="\U0001F6E1\uFE0F",
    layout="wide"
)

# Custom UI styling
st.markdown("""
    <style>
        /* Reduce sidebar spacing */
        [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
            gap: 0.5rem;
        }

        /* Reduce divider spacing */
        hr {
            margin-top: 0.5rem !important;
            margin-bottom: 0.5rem !important;
        }

        /* Reduce top padding */
        [data-testid="stSidebarContent"] {
            padding-top: 1rem;
        }

        .block-container {
            padding-top: 2rem;
            padding-bottom: 1rem;
        }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

st.title("\U0001F6E1\uFE0F RAG_Shield")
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
                        st.session_state["messages"] = []

                        st.rerun()

                    elif response.status_code == 401:
                        st.error("Invalid username or password.")

                    elif response.status_code == 429:
                        st.error(
                            "Too many login attempts. Please try again later."
                        )

                    else:
                        st.error("Authentication failed.")

                except requests.exceptions.RequestException:
                    st.error("Unable to connect to backend.")


# Dashboard after login
else:

    # Sidebar
    with st.sidebar:

        st.header("\U0001F464 User Profile")

        st.write("Username:", st.session_state["username"])
        st.write("Tenant:", st.session_state["tenant_id"])
        st.write("Role:", st.session_state["role"].upper())

        st.divider()

        st.success("Authenticated")

        st.divider()

        # Logout functionality
        if st.button("Logout", width="stretch"):

            st.session_state.clear()
            st.rerun()

        st.divider()

        # Role-based navigation
        st.header("Navigation")

        if st.session_state["role"] == "admin":

            page = st.radio(
                "Select Page",
                ["AI Chat", "Audit Logs"]
            )

        else:

            page = st.radio(
                "Select Page",
                ["AI Chat"]
            )

    # AI Chat page
    if page == "AI Chat":

        st.header(
            f"Welcome, {st.session_state['username']}!"
        )

        st.write("Ask questions from your authorized documents.")

        # Initialize chat history
        if "messages" not in st.session_state:
            st.session_state["messages"] = []

        # Display previous messages
        for message in st.session_state["messages"]:

            with st.chat_message(message["role"]):

                st.write(message["content"])

                if message.get("sources"):

                    with st.expander("Document Sources"):
                        st.json(message["sources"])

        # Accept user question
        question = st.chat_input("Ask a question...")

        if question:

            st.session_state["messages"].append({
                "role": "user",
                "content": question
            })

            with st.chat_message("user"):
                st.write(question)

            with (
                st.chat_message("assistant"),
                st.spinner("Searching authorized documents...")
            ):

                try:

                    response = requests.post(
                        f"{API_URL}/ask",
                        json={"question": question},
                        auth=(
                            st.session_state["username"],
                            st.session_state["password"]
                        ),
                        timeout=120
                    )

                    if response.status_code == 200:

                        result = response.json()

                        answer = result["answer"]
                        sources = result.get("sources", [])

                        st.write(answer)

                        if sources:

                            with st.expander("Document Sources"):
                                st.json(sources)

                        st.session_state["messages"].append({
                            "role": "assistant",
                            "content": answer,
                            "sources": sources
                        })

                    elif response.status_code == 400:

                        st.error(
                            "Request rejected. Invalid or potentially unsafe input."
                        )

                    elif response.status_code == 401:

                        st.session_state.clear()
                        st.rerun()

                    elif response.status_code == 403:

                        st.error(
                            "Access denied. Insufficient permissions."
                        )

                    elif response.status_code == 422:

                        st.error(
                            "Invalid question. Please check your input."
                        )

                    elif response.status_code == 429:

                        st.error(
                            "Too many requests. Please try again later."
                        )

                    elif response.status_code == 500:

                        st.error("Internal server error.")

                    else:

                        st.error("Unable to generate answer.")

                except requests.exceptions.Timeout:

                    st.error(
                        "Request timed out. Please try again."
                    )

                except requests.exceptions.ConnectionError:

                    st.error("Backend server is unavailable.")

                except requests.exceptions.RequestException:

                    st.error(
                        "An unexpected connection error occurred."
                    )

    # Admin-only Audit Logs page
    elif page == "Audit Logs":

        if st.session_state["role"] != "admin":

            st.error("Access denied. Admin privileges required.")
            st.stop()

        st.header("\U0001F4CB Audit Logs")

        st.write("Tenant:", st.session_state["tenant_id"])

        with st.spinner("Loading audit logs..."):

            try:

                response = requests.get(
                    f"{API_URL}/audit-logs",
                    auth=(
                        st.session_state["username"],
                        st.session_state["password"]
                    ),
                    timeout=10
                )

                if response.status_code == 200:

                    result = response.json()

                    st.metric(
                        "Total Audit Logs",
                        result["total_logs"]
                    )

                    logs = result["logs"]

                    if logs:

                        df = pd.DataFrame(logs)

                        st.dataframe(
                            df,
                            width="stretch",
                            hide_index=True
                        )

                    else:

                        st.info("No audit logs found.")

                elif response.status_code == 401:

                    st.session_state.clear()
                    st.rerun()

                elif response.status_code == 403:

                    st.error(
                        "Access denied. Admin privileges required."
                    )

                elif response.status_code == 429:

                    st.error(
                        "Too many requests. Please try again later."
                    )

                else:

                    st.error("Unable to retrieve audit logs.")

            except requests.exceptions.Timeout:

                st.error("Request timed out. Please try again.")

            except requests.exceptions.ConnectionError:

                st.error("Backend server is unavailable.")

            except requests.exceptions.RequestException:

                st.error(
                    "An unexpected connection error occurred."
                )
