# ✦ Zenith AI – Personal AI Chatbot

Zenith AI is an AI-powered chatbot built using Python and Streamlit. It provides users with an interactive interface to ask questions, explore topics, get coding assistance, generate content and receive AI-powered responses.

## Features

- **User Authentication:** Secure registration and login.
- **AI Chat:** Ask questions across a wide range of topics.
- **Gemini Integration:** Uses Google's Gemini AI for responses.
- **FAQ Support:** NLP-based FAQ matching.
- **Chat History:** Automatically saves conversations.
- **Rename Conversations:** Rename saved chats.
- **Delete Conversations:** Delete individual or all chats.
- **Export Conversations:** Download chats as text files.
- **Quick Suggestions:** Example prompts for new users.
- **User-Friendly Interface:** Simple interface designed with Streamlit.

## Technologies Used

- Python
- Streamlit
- Google Gemini API
- SQLite
- NLTK
- Scikit-learn
- Bcrypt

## Project Structure

```text
Zenith AI/
├── app.py
├── chatbot_engine.py
├── auth.py
├── chat_history.py
├── faqs.json
├── requirements.txt
├── .gitignore
└── .env
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the project folder

```bash
cd Zenith-AI
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure your API key

Create a `.env` file and add your Gemini API key.

```text
GEMINI_API_KEY=your_api_key_here
```

Replace `your_api_key_here` with your own API key.

### 5. Run the application

```bash
streamlit run app.py
```

## Usage

1. Create an account or sign in.
2. Start a new conversation.
3. Enter any question in the chat input.
4. Receive an AI-generated response.
5. Reopen, rename, delete or export conversations.

## Project Purpose

This project was developed as part of the CodeAlpha Artificial Intelligence Internship to explore chatbot development, Natural Language Processing, AI integration and application development using Python.

## Future Enhancements

- Voice input and speech responses.
- Improved chatbot interface.
- More personalization options.
- Additional AI capabilities.

---

**Built with Python, Streamlit and Gemini AI.**