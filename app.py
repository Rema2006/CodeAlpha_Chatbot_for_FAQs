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
    page_title="Lumora",
    page_icon="✦",
    layout="wide"
)

init_db()
init_history_db()

# ---------- DESIGN ----------
st.markdown("""
<style>
.stApp {
    background: #FAF8F5 !important;
    color: #292724 !important;
}

[data-testid="stHeader"] {
    background: transparent !important;
}

.block-container {
    max-width: 900px;
    padding-top: 2rem !important;
}

h1, h2, h3, h4 {
    color: #46352F !important;
}

.stTextInput label,
.stTextInput label p {
    color: #46352F !important;
}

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

.stTextInput div[data-baseweb="input"] {
    border: 1px solid #D8C8B8 !important;
}

.stTextInput div[data-baseweb="input"]:focus-within {
    border: 1px solid #D8C8B8 !important;
    box-shadow: none !important;
}

.stTextInput input:-webkit-autofill,
.stTextInput input:-webkit-autofill:hover,
.stTextInput input:-webkit-autofill:focus,
.stTextInput input:-webkit-autofill:active {
    -webkit-text-fill-color: #292724 !important;
    -webkit-box-shadow: 0 0 0 1000px #FFFFFF inset !important;
    background-color: #FFFFFF !important;
}

div[data-baseweb="input"] button {
    background-color: #FFFFFF !important;
    color: #46352F !important;
}

[data-testid="stForm"] {
    background-color: #FAF8F5 !important;
    border: 1px solid #E3D8CD !important;
    border-radius: 16px !important;
    padding: 20px !important;
}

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
    "suggested_prompt": None,
    "enhanced_prompt_result": None,
    "chat_summary": None,
    "summary_chat_id": None,
    "text_analyzer_result": None,
    "writing_result": None,
    "idea_result": None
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
            "<h1 style='text-align:center;'>✦ Lumora</h1>",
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

                        st.session_state.chat_summary = None
                        st.session_state.summary_chat_id = None

                        st.session_state.enhanced_prompt_result = None
                        st.session_state.suggested_prompt = None

                        st.session_state.text_analyzer_result = None
                        st.session_state.writing_result = None
                        st.session_state.idea_result = None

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
            st.write("Join Lumora.")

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

    st.markdown("## ✦ Lumora")
    st.caption(f"Signed in: {st.session_state.email}")

    # AI MODES
    st.markdown("### 🧠 AI Mode")

    ai_mode = st.selectbox(
        "Choose how Lumora responds",
        [
            "🌐 General Mode",
            "📚 Study Mode",
            "💻 Coding Mode",
            "🎨 Creative Mode",
            "💼 Professional Mode",
            "🎤 Interview Mode",
            "🌱 Simple Mode"
        ],
        key="lumora_ai_mode"
    )

    # NEW CHAT
    if st.button("＋ New chat", use_container_width=True):

        st.session_state.messages = []
        st.session_state.current_chat_id = None
        st.session_state.editing_chat_id = None
        st.session_state.suggested_prompt = None

        st.session_state.chat_summary = None
        st.session_state.summary_chat_id = None

        st.session_state.enhanced_prompt_result = None

        st.session_state.text_analyzer_result = None
        st.session_state.writing_result = None
        st.session_state.idea_result = None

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

                    st.session_state.chat_summary = None
                    st.session_state.summary_chat_id = None

                    st.session_state.enhanced_prompt_result = None

                    st.session_state.text_analyzer_result = None
                    st.session_state.writing_result = None
                    st.session_state.idea_result = None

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

                        st.session_state.chat_summary = None
                        st.session_state.summary_chat_id = None

                        st.session_state.text_analyzer_result = None
                        st.session_state.writing_result = None
                        st.session_state.idea_result = None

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

                st.session_state.chat_summary = None
                st.session_state.summary_chat_id = None

                st.session_state.enhanced_prompt_result = None
                st.session_state.suggested_prompt = None

                st.session_state.text_analyzer_result = None
                st.session_state.writing_result = None
                st.session_state.idea_result = None

                st.rerun()

        with col_no:

            if st.button("Cancel", key="cancel_delete_all"):

                st.session_state.confirm_clear = False
                st.rerun()

    st.markdown("---")

    with st.expander("About Lumora"):
        st.write("Your personal AI assistant.")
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

        st.session_state.chat_summary = None
        st.session_state.summary_chat_id = None

        st.session_state.enhanced_prompt_result = None
        st.session_state.suggested_prompt = None

        st.session_state.text_analyzer_result = None
        st.session_state.writing_result = None
        st.session_state.idea_result = None

        st.rerun()


# ---------- MAIN CHAT ----------
st.markdown("### ✦ Lumora")


# ---------- CLEAN DASHBOARD ----------
if not st.session_state.messages:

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

        # COPY RESPONSE BOX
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
if st.session_state.messages:

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 18)

    pdf.cell(
        0, 12,
        "Lumora - Chat History",
        new_x="LMARGIN",
        new_y="NEXT"
    )

    pdf.ln(5)

    for message in st.session_state.messages:

        role = "You" if message["role"] == "user" else "Lumora"
        content = message["content"]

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
        file_name="Lumora_Chat.pdf",
        mime="application/pdf",
        key="lumora_download_pdf",
        use_container_width=True
    )


# ---------- CHAT SUMMARY ----------
if st.session_state.messages:

    with st.expander("📝 Summarize this conversation"):

        st.write(
            "Generate a summary of your current conversation."
        )

        if st.button(
            "📝 Generate Chat Summary",
            key="generate_chat_summary"
        ):

            summary_instruction = (
                "Summarize the entire conversation below. "
                "Organize the summary into these sections when relevant:\n"
                "1. Main topic\n"
                "2. Key points discussed\n"
                "3. Important information\n"
                "4. Decisions or conclusions\n"
                "5. Next steps or action items\n\n"
                "Keep the summary concise, clear and easy to understand. "
                "Do not invent information. Summarize the conversation."
            )

            with st.spinner("Creating your summary..."):

                summary = st.session_state.chatbot.get_response(
                    summary_instruction,
                    st.session_state.messages
                )

            st.session_state.chat_summary = summary
            st.session_state.summary_chat_id = (
                st.session_state.current_chat_id
            )

        # DISPLAY SUMMARY
        if (
            st.session_state.chat_summary
            and st.session_state.summary_chat_id
            == st.session_state.current_chat_id
        ):

            st.markdown("### 📝 Conversation Summary")

            st.markdown(st.session_state.chat_summary)

            st.text_area(
                "Copy summary",
                value=st.session_state.chat_summary,
                height=200,
                key="chat_summary_copy",
                disabled=True,
                label_visibility="collapsed"
            )


# ---------- AI TEXT ANALYZER ----------
with st.expander("🔍 AI Text Analyzer"):

    st.write(
        "Paste text, articles, notes or any content. "
        "Lumora will analyze it for you."
    )

    analyzer_text = st.text_area(
        "Enter or paste your text",
        placeholder="Paste your text here...",
        height=200,
        key="analyzer_input"
    )

    analyzer_task = st.selectbox(
        "What do you want to do?",
        [
            "Summarize Text",
            "Explain in Simple Words",
            "Extract Key Points",
            "Analyze the Text",
            "Find Pros and Cons",
            "Generate Questions from Text",
            "Check Grammar and Improve"
        ],
        key="analyzer_task"
    )

    if st.button(
        "🔍 Analyze Text",
        key="analyze_text_button",
        use_container_width=True
    ):

        if not analyzer_text.strip():

            st.warning("Please enter some text first.")

        else:

            analyzer_instructions = {
                "Summarize Text": (
                    "Create a clear and concise summary of the given text. "
                    "Preserve the important information."
                ),

                "Explain in Simple Words": (
                    "Explain the given text in simple English. "
                    "Explain difficult words and concepts with examples."
                ),

                "Extract Key Points": (
                    "Extract the most important points from the given text. "
                    "Organize them using clear headings and bullet points."
                ),

                "Analyze the Text": (
                    "Analyze the given text in detail. Explain its main topic, "
                    "meaning, tone, important arguments and conclusions."
                ),

                "Find Pros and Cons": (
                    "Identify the advantages and disadvantages discussed "
                    "or implied in the given text. Clearly separate pros and cons."
                ),

                "Generate Questions from Text": (
                    "Generate useful questions based on the provided text. "
                    "Include a mixture of factual and understanding questions "
                    "and provide answers."
                ),

                "Check Grammar and Improve": (
                    "Correct grammar, spelling, punctuation and clarity. "
                    "Preserve the original meaning while improving the text."
                )
            }

            analysis_prompt = (
                analyzer_instructions[analyzer_task]
                + "\n\nText to process:\n"
                + analyzer_text
            )

            with st.spinner("Analyzing your text..."):

                result = st.session_state.chatbot.get_response(
                    analysis_prompt,
                    []
                )

            st.session_state.text_analyzer_result = result

    # DISPLAY ANALYZER RESULT
    if st.session_state.text_analyzer_result:

        st.markdown("### 📄 Analysis Result")

        st.markdown(st.session_state.text_analyzer_result)

        st.text_area(
            "Copy analysis",
            value=st.session_state.text_analyzer_result,
            height=200,
            key="analyzer_copy_result",
            disabled=True,
            label_visibility="collapsed"
        )


# ---------- AI WRITING ASSISTANT ----------
with st.expander("✍️ AI Writing Assistant"):

    st.write(
        "Write, rewrite, improve or correct your content."
    )

    writing_task = st.selectbox(
        "Choose a writing task",
        [
            "Write an Email",
            "Write an Essay",
            "Write a Professional Message",
            "Write a Social Media Caption",
            "Rewrite My Text",
            "Correct Grammar",
            "Make Text Professional",
            "Make Text Simple",
            "Create a Resume Section",
            "Write a Speech"
        ],
        key="writing_task"
    )

    writing_input = st.text_area(
        "Describe what you want to write or enter your existing text",
        placeholder="Enter your instructions or text here...",
        height=180,
        key="writing_input"
    )

    writing_tone = st.selectbox(
        "Choose tone",
        [
            "Natural",
            "Professional",
            "Friendly",
            "Formal",
            "Creative",
            "Simple"
        ],
        key="writing_tone"
    )

    if st.button(
        "✍️ Generate Writing",
        key="writing_generate_button",
        use_container_width=True
    ):

        if not writing_input.strip():

            st.warning("Please enter your instructions or text.")

        else:

            writing_instructions = {
                "Write an Email": (
                    "Write a complete email based on the user's instructions. "
                    "Include an appropriate subject line and email body."
                ),

                "Write an Essay": (
                    "Write a well-organized essay with an introduction, "
                    "main body and conclusion."
                ),

                "Write a Professional Message": (
                    "Create a clear, polished and professional message."
                ),

                "Write a Social Media Caption": (
                    "Create engaging social media captions. "
                    "Give a few suitable alternatives when appropriate."
                ),

                "Rewrite My Text": (
                    "Rewrite the provided text to improve clarity, flow "
                    "and readability while preserving the original meaning."
                ),

                "Correct Grammar": (
                    "Correct grammar, spelling and punctuation. "
                    "Preserve the original meaning."
                ),

                "Make Text Professional": (
                    "Rewrite the content in a professional and polished tone."
                ),

                "Make Text Simple": (
                    "Rewrite the content using simple, easy-to-understand words."
                ),

                "Create a Resume Section": (
                    "Create a professional resume section based on the user's "
                    "information. Do not invent qualifications or experience."
                ),

                "Write a Speech": (
                    "Create a natural speech with an introduction, main points "
                    "and conclusion. Make it suitable for speaking aloud."
                )
            }

            writing_prompt = (
                writing_instructions[writing_task]
                + "\n\nTone: "
                + writing_tone
                + "\n\nUser instructions or content:\n"
                + writing_input
            )

            with st.spinner("Writing..."):

                result = st.session_state.chatbot.get_response(
                    writing_prompt,
                    []
                )

            st.session_state.writing_result = result

    # DISPLAY WRITING RESULT
    if st.session_state.writing_result:

        st.markdown("### ✨ Generated Content")

        st.markdown(st.session_state.writing_result)

        st.text_area(
            "Copy generated content",
            value=st.session_state.writing_result,
            height=250,
            key="writing_copy_result",
            disabled=True,
            label_visibility="collapsed"
        )


# ---------- IDEA GENERATOR ----------
with st.expander("💡 Idea Generator"):

    st.write(
        "Generate creative and useful ideas for any purpose."
    )

    idea_category = st.selectbox(
        "Choose a category",
        [
            "Project Ideas",
            "Business Ideas",
            "Content Ideas",
            "Presentation Ideas",
            "Event Ideas",
            "Startup Ideas",
            "Research Ideas",
            "Personal Goals",
            "Any Other Ideas"
        ],
        key="idea_category"
    )

    idea_topic = st.text_input(
        "Topic or area",
        placeholder="Example: Artificial Intelligence, college, business...",
        key="idea_topic"
    )

    idea_details = st.text_area(
        "Additional requirements (optional)",
        placeholder="Example: Beginner-friendly, low budget, unique...",
        height=120,
        key="idea_details"
    )

    idea_count = st.selectbox(
        "Number of ideas",
        [5, 10, 15, 20],
        key="idea_count"
    )

    if st.button(
        "💡 Generate Ideas",
        key="idea_generate_button",
        use_container_width=True
    ):

        if not idea_topic.strip():

            st.warning("Please enter a topic.")

        else:

            idea_prompt = (
                "Generate "
                + str(idea_count)
                + " creative, useful and distinct ideas.\n\n"
                + "Category: "
                + idea_category
                + "\nTopic: "
                + idea_topic
                + "\nAdditional requirements: "
                + (idea_details if idea_details.strip() else "None")
                + "\n\nFor each idea, provide a title, short explanation "
                + "and useful details when appropriate. "
                + "Avoid repetitive or generic ideas."
            )

            with st.spinner("Generating ideas..."):

                result = st.session_state.chatbot.get_response(
                    idea_prompt,
                    []
                )

            st.session_state.idea_result = result

    # DISPLAY IDEA RESULT
    if st.session_state.idea_result:

        st.markdown("### 💡 Generated Ideas")

        st.markdown(st.session_state.idea_result)

        st.text_area(
            "Copy ideas",
            value=st.session_state.idea_result,
            height=250,
            key="idea_copy_result",
            disabled=True,
            label_visibility="collapsed"
        )


# ---------- SMART PROMPT ENHANCER ----------
with st.expander("✨ Smart Prompt Enhancer"):

    st.write(
        "Turn a simple question into a better AI prompt."
    )

    prompt_to_enhance = st.text_area(
        "Enter your prompt",
        placeholder="Example: Explain machine learning...",
        key="prompt_enhancer_input"
    )

    if st.button(
        "✨ Enhance Prompt",
        key="enhance_prompt_button"
    ):

        if prompt_to_enhance.strip():

            with st.spinner("Enhancing your prompt..."):

                enhancer_instruction = (
                    "Rewrite the user's prompt to make it clearer, "
                    "more detailed, and effective for an AI assistant. "
                    "Preserve the original intent. Do not answer the prompt. "
                    "Return only the improved prompt.\n\n"
                    "Original prompt: "
                    + prompt_to_enhance
                )

                enhanced_prompt = st.session_state.chatbot.get_response(
                    enhancer_instruction,
                    []
                )

                st.session_state.enhanced_prompt_result = enhanced_prompt

        else:
            st.warning("Please enter a prompt first.")

    # DISPLAY ENHANCED PROMPT
    if st.session_state.get("enhanced_prompt_result"):

        st.markdown("#### ✨ Enhanced Prompt")

        st.text_area(
            "Review your enhanced prompt",
            value=st.session_state.enhanced_prompt_result,
            height=180,
            key="enhanced_prompt_display",
            disabled=True
        )

        if st.button(
            "Use Enhanced Prompt",
            key="use_enhanced_prompt"
        ):

            st.session_state.suggested_prompt = (
                st.session_state.enhanced_prompt_result
            )

            st.session_state.enhanced_prompt_result = None
            st.rerun()


# ---------- CHAT INPUT ----------
prompt = st.chat_input(
    "Ask anything...",
    key="lumora_main_chat_input"
)


# ---------- HANDLE SUGGESTED PROMPT ----------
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

        # AI MODE INSTRUCTIONS
        mode_instructions = {

            "🌐 General Mode": (
                "Answer helpfully, accurately and naturally. "
                "Provide useful information and examples when needed."
            ),

            "📚 Study Mode": (
                "Act as a patient teacher. Explain concepts clearly "
                "with definitions, examples, important points and "
                "easy explanations suitable for students."
            ),

            "💻 Coding Mode": (
                "Act as an expert programming tutor. Provide correct "
                "code, explain it step by step, help debug errors "
                "and suggest improvements."
            ),

            "🎨 Creative Mode": (
                "Be creative and imaginative. Help with stories, "
                "brainstorming, creative writing, ideas and designs."
            ),

            "💼 Professional Mode": (
                "Respond in a professional, formal and polished manner. "
                "Use clear structure, professional language and "
                "well-organized explanations."
            ),

            "🎤 Interview Mode": (
                "Act as an interview coach. Explain concepts, provide "
                "interview questions, sample answers and preparation tips."
            ),

            "🌱 Simple Mode": (
                "Explain everything in very simple English. Use short "
                "sentences, easy words and relatable examples."
            )
        }

        selected_instruction = mode_instructions.get(
            ai_mode,
            mode_instructions["🌐 General Mode"]
        )

        mode_prompt = (
            selected_instruction
            + "\n\nUser question: "
            + prompt
        )

        # GENERATE RESPONSE
        with st.spinner("Thinking..."):

            answer = st.session_state.chatbot.get_response(
                mode_prompt,
                history
            )

        st.markdown(answer)

        # COPY RESPONSE BOX
        st.text_area(
            "Copy response",
            value=answer,
            height=min(max(120, len(answer) // 3), 400),
            key=f"copy_response_latest_{chat_id}",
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
    ✦ Lumora · Your personal AI assistant<br>
    Built with Streamlit & Gemini
</div>
""", unsafe_allow_html=True)