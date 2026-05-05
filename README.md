# 🇱🇰 සිංහල AI Chatbot — Offline

A fully offline Sinhala chatbot powered by OLLAMA + Streamlit.

---

## ✅ Requirements
- Python 3.10+
- [OLLAMA](https://ollama.com) installed
- ~5GB disk space for the model

---

## 🚀 Setup Steps

### 1. Install OLLAMA
Download from: https://ollama.com/download
(Do this once — then you can go fully offline)

### 2. Download the Sinhala model (needs internet ONCE)
```bash
ollama pull aya:8b
```
> Alternative if your PC has less than 8GB RAM:
> `ollama pull gemma3:4b`

### 3. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 4. Start OLLAMA server (keep this terminal open)
```bash
ollama serve
```

### 5. Run the chatbot (in a new terminal)
```bash
streamlit run app.py
```

### 6. Open browser
Go to: http://localhost:8501

---

## 📁 Project Structure
```
sinhala-chatbot/
├── app.py              ← Streamlit UI
├── ollama_client.py    ← OLLAMA API wrapper (streaming)
├── config.py           ← Model name, system prompt
├── requirements.txt    ← Python dependencies
└── README.md
```

---

## 🔒 Offline Operation
Once the model is downloaded, you can:
- Disable WiFi
- Disconnect the network cable
- The chatbot still works 100% locally

---

## 🤖 Model Recommendation
| Model     | RAM Needed | Sinhala Quality |
|-----------|-----------|----------------|
| aya:8b    | ~8GB      | ⭐⭐⭐⭐⭐ Best     |
| aya:35b   | ~20GB     | ⭐⭐⭐⭐⭐ Better   |
| gemma3:4b | ~4GB      | ⭐⭐⭐ Good        |
