
import streamlit as st
from fpdf import FPDF

from chatbot_engine import FAQChatbot
from auth import init_db, register_user, login_user
from chat_history import (
    init_history_db,
    create_chat,
    save_message,
    get_user_chats,
    get_chat_messages,
    delete_chat,
    update_chat_title,
    delete_all_chats
)

# ---------- CONFIG ----------
st.set_page_config(
    page_title="Zenith AI",
    page_icon="✦",
    layout="wide"
)

init_db()
init_history_db()

# ---------- DESIGN ----------
st.markdown("""
<style>

/* Main background */
.stApp {
    background: #FAF8F5 !important;
    color: #292724 !important;
}

[data-testid="stHeader"] {
    background: transparent !important;
}

/* Main content */
.block-container {
    max-width: 900px;
    padding-top: 2rem !important;
}

h1, h2, h3, h4 {
    color: #46352F !important;
}

/* Input labels */
.stTextInput label,
.stTextInput label p {
    color: #46352F !important;
}

/* Text input backgrounds */
.stTextInput div[data-baseweb="input"],
.stTextInput div[data-baseweb="input"] > div,
.stTextInput div[data-baseweb="input"] div,
.stTextInput input {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
    color: #292724 !important;
    -webkit-text-fill-color: #292724 !important;
    box-shadow: none !important;
    border-radius: 10px !important;
}

/* Input border */
.stTextInput div[data-baseweb="input"] {
    border: 1px solid #D8C8B8 !important;
}

/* Focused input */
.stTextInput div[data-baseweb="input"]:focus-within {
    border: 1px solid #D8C8B8 !important;
    box-shadow: none !important;
}

/* Chrome autofill */
.stTextInput input:-webkit-autofill,
.stTextInput input:-webkit-autofill:hover,
.stTextInput input:-webkit-autofill:focus,
.stTextInput input:-webkit-autofill:active {
    -webkit-text-fill-color: #292724 !important;
    -webkit-box-shadow: 0 0 0 1000px #FFFFFF inset !important;
    background-color: #FFFFFF !important;
}

/* Password visibility button */
div[data-baseweb="input"] button {
    background-color: #FFFFFF !important;
    color: #46352F !important;
}

/* Forms */
[data-testid="stForm"] {
    background-color: #FAF8F5 !important;
    border: 1px solid #E3D8CD !important;
    border-radius: 16px !important;
    padding: 20px !important;
}

/* Buttons */
.stButton button,
.stFormSubmitButton button {
    background-color: #89566E !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 500 !important;
    min-height: 44px !important;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    background-color: #704357 !important;
    color: #FFFFFF !important;
}

/* Alerts */
[data-testid="stAlert"] {
    background-color: #F7E8E3 !important;
    border: 1px solid #E8C9BD !important;
    border-radius: 12px !important;
    color: #713D32 !important;
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] div,
[data-testid="stAlert"] span {
    color: #713D32 !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #F0EDE7 !important;
    border-right: 1px solid #E3D8CD !important;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span {
    color: #34312D !important;
}

[data-testid="stSidebar"] button {
    background-color: #FAF8F5 !important;
    border: 1px solid #E3D8CD !important;
    border-radius: 12px !important;
}

[data-testid="stSidebar"] button p {
    color: #46352F !important;
}

/* Chat input */
[data-testid="stChatInput"] {
    background-color: #FFFFFF !important;
    border: 1px solid #DED6CB !important;
    border-radius: 24px !important;
    padding: 5px !important;
}

[data-testid="stChatInput"]:focus-within {
    border: 2px solid #89566E !important;
}

[data-testid="stChatInput"] textarea {
    background-color: #FFFFFF !important;
    color: #292724 !important;
    -webkit-text-fill-color: #292724 !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #77716A !important;
    opacity: 1 !important;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background-color: #F1ECE5 !important;
    border-radius: 18px !important;
    padding: 18px !important;
    margin-bottom: 12px !important;
}

[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li {
    color: #292724 !important;
    font-size: 16px !important;
    line-height: 1.7 !important;
}

/* WHITE COPY BOX */
.stTextArea textarea {
    background-color: #FFFFFF !important;
    color: #292724 !important;
    -webkit-text-fill-color: #292724 !important;
    border: 1px solid #E3D8CD !important;
    border-radius: 12px !important;
    box-shadow: none !important;
    color-scheme: light !important;
    opacity: 1 !important;
}

.stTextArea textarea:disabled {
    background-color: #FFFFFF !important;
    color: #292724 !important;
    -webkit-text-fill-color: #292724 !important;
    opacity: 1 !important;
}

/* Main headings */
[data-testid="stMarkdownContainer"] h2 {
    font-size: 30px !important;
    font-weight: 600 !important;
}

[data-testid="stMainBlockContainer"] {
    padding-top: 2rem !important;
}

hr {
    border-color: #E4DDD4 !important;
}

</style>
""", unsafe_allow_html=True)


# ---------- SESSION STATE ----------
defaults = {
    "logged_in": False,
    "email": "",
    "auth_page": "login",
    "messages": [],
    "chat_list": [],
    "current_chat_id": None,
    "chatbot": None,
    "editing_chat_id": None,
    "confirm_clear": False,
    "suggested_prompt": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

if st.session_state.chatbot is None:
    st.session_state.chatbot = FAQChatbot()


# ---------- LOGIN / REGISTER ----------
if not st.session_state.logged_in:

    st.markdown("<br><br>", unsafe_allow_html=True)

    left, center, right = st.columns([1, 1.5, 1])

    with center:

        st.markdown(
            "<h1 style='text-align:center;'>✦ Zenith AI</h1>",
            unsafe_allow_html=True
        )

        st.markdown(
            "<p style='text-align:center;'>Your personal AI assistant</p>",
            unsafe_allow_html=True
        )

        st.markdown("<br>", unsafe_allow_html=True)

        # LOGIN
        if st.session_state.auth_page == "login":

            st.markdown("### Welcome back")
            st.write("Sign in to continue.")

            with st.form("login_form"):

                email = st.text_input(
                    "Email address",
                    key="login_email"
                )

                password = st.text_input(
                    "Password",
                    type="password",
                    key="login_password"
                )

                submit = st.form_submit_button(
                    "Sign In",
                    use_container_width=True
                )

                if submit:

                    if login_user(email, password):

                        st.session_state.logged_in = True
                        st.session_state.email = email.strip().lower()
                        st.session_state.messages = []
                        st.session_state.current_chat_id = None
                        st.session_state.editing_chat_id = None
                        st.rerun()

                    else:
                        st.error("Invalid email or password.")

            if st.button(
                "Create an account",
                use_container_width=True
            ):
                st.session_state.auth_page = "register"
                st.rerun()

        # REGISTER
        else:

            st.markdown("### Create your account")
            st.write("Join Zenith AI.")

            with st.form("register_form"):

                new_email = st.text_input(
                    "Email address",
                    key="register_email"
                )

                new_password = st.text_input(
                    "Password",
                    type="password",
                    key="register_password"
                )

                confirm_password = st.text_input(
                    "Confirm password",
                    type="password",
                    key="confirm_password"
                )

                submit = st.form_submit_button(
                    "Create Account",
                    use_container_width=True
                )

                if submit:

                    if not new_email or not new_password:
                        st.error("Please fill in all fields.")

                    elif new_password != confirm_password:
                        st.error("Passwords do not match.")

                    else:
                        success, message = register_user(
                            new_email,
                            new_password
                        )

                        if success:
                            st.success(message)
                            st.session_state.auth_page = "login"
                            st.rerun()

                        else:
                            st.error(message)

            if st.button(
                "Back to Login",
                use_container_width=True
            ):
                st.session_state.auth_page = "login"
                st.rerun()

    st.stop()


# ---------- CHAT SIDEBAR ----------
with st.sidebar:

    st.markdown("## ✦ Zenith AI")
    st.caption(f"Signed in: {st.session_state.email}")

    # NEW CHAT
    if st.button("＋ New chat", use_container_width=True):

        st.session_state.messages = []
        st.session_state.current_chat_id = None
        st.session_state.editing_chat_id = None
        st.session_state.suggested_prompt = None
        st.rerun()

    st.markdown("---")
    st.markdown("### History")

    # FETCH SAVED CHATS
    saved_chats = get_user_chats(st.session_state.email)

    if saved_chats:

        for chat_id, chat_title in saved_chats:

            col1, col2, col3 = st.columns([4, 1.5, 1.5])

            # OPEN CHAT
            with col1:

                if st.button(
                    chat_title,
                    key=f"open_chat_{chat_id}",
                    use_container_width=True
                ):

                    st.session_state.current_chat_id = chat_id

                    st.session_state.messages = [
                        {"role": role, "content": content}
                        for role, content in get_chat_messages(
                            chat_id,
                            st.session_state.email
                        )
                    ]

                    st.session_state.editing_chat_id = None
                    st.session_state.suggested_prompt = None
                    st.rerun()

            # EDIT CHAT TITLE
            with col2:

                if st.button(
                    "Edit",
                    key=f"edit_chat_{chat_id}",
                    help="Rename chat"
                ):

                    st.session_state.editing_chat_id = chat_id
                    st.rerun()

            # DELETE CHAT
            with col3:

                if st.button(
                    "Del",
                    key=f"delete_chat_{chat_id}",
                    help="Delete chat"
                ):

                    delete_chat(
                        chat_id,
                        st.session_state.email
                    )

                    if st.session_state.current_chat_id == chat_id:
                        st.session_state.current_chat_id = None
                        st.session_state.messages = []

                    if st.session_state.editing_chat_id == chat_id:
                        st.session_state.editing_chat_id = None

                    st.rerun()

            # RENAME FORM
            if st.session_state.editing_chat_id == chat_id:

                with st.form(f"rename_form_{chat_id}"):

                    new_title = st.text_input(
                        "New chat title",
                        value=chat_title,
                        key=f"rename_input_{chat_id}"
                    )

                    save_title = st.form_submit_button("Save title")

                    if save_title:

                        cleaned_title = new_title.strip()

                        if cleaned_title:

                            update_chat_title(
                                chat_id,
                                st.session_state.email,
                                cleaned_title
                            )

                            st.session_state.editing_chat_id = None
                            st.rerun()

                        else:
                            st.error("Title cannot be empty.")

                if st.button(
                    "Cancel rename",
                    key=f"cancel_rename_{chat_id}"
                ):
                    st.session_state.editing_chat_id = None
                    st.rerun()

    else:
        st.caption("Your chats will appear here.")

    # CLEAR ALL CHAT HISTORY
    if st.button("🗑 Clear all chats", use_container_width=True):
        st.session_state.confirm_clear = True

    if st.session_state.confirm_clear:

        st.warning("Are you sure you want to delete all your chats?")

        col_yes, col_no = st.columns(2)

        with col_yes:

            if st.button("Yes, delete all", key="confirm_delete_all"):

                delete_all_chats(st.session_state.email)

                st.session_state.messages = []
                st.session_state.current_chat_id = None
                st.session_state.editing_chat_id = None
                st.session_state.confirm_clear = False

                st.rerun()

        with col_no:

            if st.button("Cancel", key="cancel_delete_all"):

                st.session_state.confirm_clear = False
                st.rerun()

    st.markdown("---")

    with st.expander("About Zenith AI"):
        st.write("Your AI assistant.")
        st.caption("Powered by Gemini.")

    # LOGOUT
    if st.button("Log out", use_container_width=True):

        st.session_state.logged_in = False
        st.session_state.email = ""
        st.session_state.messages = []
        st.session_state.current_chat_id = None
        st.session_state.editing_chat_id = None
        st.session_state.auth_page = "login"
        st.session_state.confirm_clear = False
        st.rerun()


# ---------- MAIN CHAT ----------
st.markdown("### ✦ Zenith AI")


# ---------- QUICK SUGGESTIONS ----------
if not st.session_state.messages:

    st.markdown("#### Try asking")

    suggestion_col1, suggestion_col2 = st.columns(2)

    with suggestion_col1:

        if st.button("💡 Explain a concept", use_container_width=True):

            st.session_state.suggested_prompt = (
                "Explain artificial intelligence in simple words with examples."
            )
            st.rerun()

        if st.button("💻 Help me with coding", use_container_width=True):

            st.session_state.suggested_prompt = (
                "Teach me Python programming with a simple example."
            )
            st.rerun()

    with suggestion_col2:

        if st.button("✍️ Write something", use_container_width=True):

            st.session_state.suggested_prompt = (
                "Help me write a professional email."
            )
            st.rerun()

        if st.button("🌍 Explore something", use_container_width=True):

            st.session_state.suggested_prompt = (
                "Tell me an interesting fact about the world."
            )
            st.rerun()

    st.markdown("<br><br>", unsafe_allow_html=True)

    st.markdown("""
    <div style="text-align:center;padding:25px;">
        <h2 style="color:#46352F !important;">
            How can I help you today?
        </h2>
        <p style="color:#77716A !important;">
            Ask anything. Explore, learn, create or solve problems.
        </p>
    </div>
    """, unsafe_allow_html=True)


# ---------- DISPLAY MESSAGES ----------
for i, message in enumerate(st.session_state.messages):

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        # WHITE COPYABLE RESPONSE BOX
        if message["role"] == "assistant":

            st.text_area(
                "Copy response",
                value=message["content"],
                height=min(
                    max(120, len(message["content"]) // 3),
                    400
                ),
                key=f"copy_response_{i}",
                disabled=True,
                label_visibility="collapsed"
            )


# ---------- EXPORT CHAT AS PDF ----------
# This section is outside the message loop.

if st.session_state.messages:

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(
        0, 12,
        "Zenith AI - Chat History",
        new_x="LMARGIN",
        new_y="NEXT"
    )

    pdf.ln(5)

    for message in st.session_state.messages:

        role = "You" if message["role"] == "user" else "Zenith AI"
        content = message["content"]

        # Convert text for basic Helvetica compatibility
        content = content.encode(
            "latin-1", "replace"
        ).decode("latin-1")

        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(
            0, 8,
            role,
            new_x="LMARGIN",
            new_y="NEXT"
        )

        pdf.set_font("Helvetica", "", 11)
        pdf.multi_cell(0, 7, content)

        pdf.ln(4)

    pdf_bytes = bytes(pdf.output())

    st.download_button(
        label="⬇ Download Chat as PDF",
        data=pdf_bytes,
        file_name="Zenith_AI_Chat.pdf",
        mime="application/pdf",
        key="zenith_download_pdf",
        use_container_width=True
    )


# ---------- CHAT INPUT ----------
prompt = st.chat_input(
    "Ask anything...",
    key="zenith_main_chat_input"
)

# HANDLE SUGGESTED PROMPT
if st.session_state.suggested_prompt:

    prompt = st.session_state.suggested_prompt
    st.session_state.suggested_prompt = None


# ---------- PROCESS USER QUESTION ----------
if prompt:

    # CREATE NEW CONVERSATION
    if st.session_state.current_chat_id is None:

        chat_title = prompt[:40]

        chat_id = create_chat(
            st.session_state.email,
            chat_title
        )

        st.session_state.current_chat_id = chat_id

    chat_id = st.session_state.current_chat_id

    # SAVE USER MESSAGE
    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

    save_message(chat_id, "user", prompt)

    # PREVIOUS CONVERSATION HISTORY
    history = st.session_state.messages[:-1]

    # DISPLAY USER QUESTION
    with st.chat_message("user"):
        st.markdown(prompt)

    # GENERATE AI RESPONSE
    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            answer = st.session_state.chatbot.get_response(
                prompt,
                history
            )

        st.markdown(answer)

        # WHITE COPYABLE RESPONSE BOX
        st.text_area(
            "Copy response",
            value=answer,
            height=min(max(120, len(answer) // 3), 400),
            key=f"copy_response_new_{st.session_state.current_chat_id}",
            disabled=True,
            label_visibility="collapsed"
        )

    # SAVE ASSISTANT RESPONSE
    st.session_state.messages.append(
        {"role": "assistant", "content": answer}
    )

    save_message(chat_id, "assistant", answer)

    st.rerun()


# ---------- FOOTER ----------
st.markdown("""
<div style="
    text-align: center;
    padding: 20px 10px;
    margin-top: 40px;
    color: #77716A;
    font-size: 13px;
">
    ✦ Zenith AI · Your personal AI assistant<br>
    Built with Streamlit & Gemini
</div>
""", unsafe_allow_html=True)
