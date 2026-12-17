# 🎬 STUDY UNIVERSE
### A Netflix-Inspired AI College Notes Chatbot

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10-blue?style=for-the-badge&logo=python">
  <img src="https://img.shields.io/badge/Streamlit-App-red?style=for-the-badge&logo=streamlit">
  <img src="https://img.shields.io/badge/Ollama-Local_AI-black?style=for-the-badge">
  <img src="https://img.shields.io/badge/ChromaDB-Vector_Database-purple?style=for-the-badge">
</p>

---

## 🔥 Welcome to Your Study Universe

Transform your college notes into an intelligent learning experience.

**Study Universe** is a Netflix-inspired AI-powered College Notes Chatbot that allows students to upload PDF notes, ask questions, explore subjects, and get intelligent answers through a modern dark-themed interface.

## ✨ Features

| Feature | Description |
|---|---|
| 🎬 Netflix-Inspired UI | Modern black-and-red cinematic interface |
| 📚 PDF Upload | Upload and interact with college notes |
| 🤖 AI Chatbot | Ask questions and receive AI-powered answers |
| 🧠 Smart Search | Retrieve relevant information using ChromaDB |
| 🔒 Local AI | Run AI models locally using Ollama |
| 📖 Subject Explorer | Explore different learning subjects |
| 🧮 Quick Calculator | Built-in calculator for study needs |
| 💬 Suggested Questions | Quick prompts for faster learning |

## 🛠️ Tech Stack

- Python
- Streamlit
- Ollama
- Llama 3.1
- ChromaDB
- PyMuPDF
- HTML & CSS

## 🚀 Installation

### 1. Clone the repository

```bash
git clone https://github.com/mgneropj/College-Notes-Chatbot.git
cd College-Notes-Chatbot
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Install Ollama models

```bash
ollama pull llama3.1
ollama pull nomic-embed-text
```

Ensure Ollama is running.

### 6. Launch the application

```bash
python -m streamlit run app.py
```

Open the local URL displayed in your terminal.

## 📂 Project Structure

```text
College-Notes-Chatbot/
│
├── app.py
├── apply_style.py
├── style.css
├── requirements.txt
├── .gitignore
├── README.md
│
├── screenshots/
│   ├── Homepage.png
│   ├── Chatbot-Answer.png
│   ├── PDF-Upload.png
│   └── Calculator.png
│
└── chroma_db/        # Local vector database (not uploaded)
```

## 🎯 Project Objective

The goal of this project is to simplify college learning by combining document-based question answering, local AI models, and an engaging user interface.

Students can interact with their notes instead of manually searching through lengthy PDFs.

## 👨‍💻 Developer

**Prathamesh Sonawane**

GitHub: [@prathamesh9112004](https://github.com/prathamesh9112004)

---

<p align="center">
  <b>⭐ If you like this project, consider giving it a star!</b>
</p>

<p align="center">
  Made with ❤️ using Python and AI
</p>

## ?? Application Preview

<p align="center">
  <img src="screenshots/Homepage.png" width="100%" alt="Study Universe Netflix-inspired homepage">
</p>

