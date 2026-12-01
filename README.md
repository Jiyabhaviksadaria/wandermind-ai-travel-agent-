# 🌊 WanderMind AI — Agentic Travel Planning Assistant

> An intelligent, autonomous travel planner powered by **LangChain + LangGraph + Groq (`openai/gpt-oss-120b`)** and a premium **Streamlit** frontend. The agent autonomously searches flights, hotels, attractions, live weather, and estimates your budget — all in one click.

---

## 📸 Preview

| Section | Description |
|---|---|
| 🏔️ **Hero Banner** | Cinematic mountain background with floating stats |
| 🗺️ **Planner Card** | 4-column input form with AI itinerary button |
| 🤖 **Feature Cards** | AI Reasoning · Flights · Hotels · Weather · Budget |
| 🏝️ **Activity Grid** | Beach · Mountains · Heritage · Islands |
| 📋 **Result View** | Formatted day-wise itinerary with download option |

---

## 🚀 Quick Start

### Step 1 — Navigate to the Project Folder

```bash
cd "C:\Users\JIYA SADARIA\OneDrive\Desktop\project 4"
```

### Step 2 — Create a Virtual Environment (Recommended)

```bash
# Create the virtual environment
python -m venv venv

# Activate it (Windows)
venv\Scripts\activate

# Activate it (Mac / Linux)
source venv/bin/activate
```

### Step 3 — Install All Dependencies

```bash
pip install -r requirements.txt
```

To install dependencies individually:

```bash
pip install streamlit
pip install langchain
pip install langchain-core
pip install langchain-community
pip install langgraph
pip install langchain-groq
pip install python-dotenv
pip install requests
```

### Step 4 — Configure Your API Key

Create or edit the `.env` file in the project root:

```bash
# Windows (PowerShell)
notepad .env
```

Add your API key inside the file:

```env
GROQ_API_KEY=your_groq_api_key_here
```

> 💡 **Get a free Groq API key** at [https://console.groq.com](https://console.groq.com)  
> The model used is: `openai/gpt-oss-120b`

### Step 5 — Run the Application

```bash
streamlit run app.py
```

The app will open automatically at:

```
http://localhost:8501
```

---

## 🧪 Test the Agent (Without UI)

Run the agent directly from the terminal to verify it's working:

```bash
python agent.py
```

---

## 🔁 Upgrade / Reinstall Dependencies

If you face any package version issues:

```bash
# Upgrade all packages
pip install --upgrade langchain langchain-core langchain-community langgraph langchain-groq streamlit

# Or force reinstall
pip install --force-reinstall -r requirements.txt
```

---

## 🛑 Stop the App

Press `Ctrl + C` in the terminal to stop the Streamlit server.

---

## 📁 Project Structure

```
project 4/
│
├── app.py                  ← 🎨 Streamlit frontend (premium UI)
├── agent.py                ← 🤖 LangGraph ReAct agent logic
├── requirements.txt        ← 📦 All Python dependencies
├── .env                    ← 🔑 API keys (do NOT share this)
├── README.md               ← 📖 This file
│
├── data/
│   ├── flights.json        ← ✈️  Sample flight dataset
│   ├── hotels.json         ← 🏨 Sample hotel dataset
│   └── places.json         ← 📍 Sample attractions dataset
│
└── tools/
    ├── flight_tool.py      ← Flight search LangChain tool
    ├── hotel_tool.py       ← Hotel recommendation tool
    ├── places_tool.py      ← Places / attractions tool
    ├── weather_tool.py     ← Open-Meteo live weather tool
    └── budget_tool.py      ← Budget estimation tool
```

---

## ⚙️ Tech Stack

| Layer | Technology |
|---|---|
| **LLM** | Groq — `openai/gpt-oss-120b` |
| **Agent Framework** | LangGraph `create_react_agent` |
| **Tools** | LangChain custom tools |
| **Weather API** | Open-Meteo (free, no key needed) |
| **Frontend** | Streamlit with custom CSS |
| **Environment** | Python `python-dotenv` |

---

## 🌤️ APIs Used

| API | Key Required | Purpose |
|---|---|---|
| [Groq API](https://console.groq.com) | ✅ Yes (Free) | LLM inference (`openai/gpt-oss-120b`) |
| [Open-Meteo](https://open-meteo.com) | ❌ No | Real-time weather forecasts |

---

## 💬 Example Queries

When the app is running, try these in the planner:

| Origin | Destination | Days | Budget |
|---|---|---|---|
| Delhi | Goa | 3 | Budget |
| Mumbai | Manali | 5 | Mid-Range |
| Bangalore | Ooty | 7 | Luxury |
| Chennai | Kerala | 10 | Mid-Range |

---

## 🐛 Troubleshooting

### ❌ `ModuleNotFoundError`
```bash
pip install -r requirements.txt
```

### ❌ `GROQ_API_KEY not found`
Make sure your `.env` file exists in the **project root** and contains:
```env
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxx
```

### ❌ Streamlit shows raw HTML code
Press **Ctrl + Shift + R** in your browser to hard-refresh the page.

### ❌ Model not found error
Edit `agent.py` and update the model name:
```python
llm = ChatGroq(model="openai/gpt-oss-120b")
```
Check available models at [https://console.groq.com/docs/models](https://console.groq.com/docs/models)

### ❌ Port already in use
```bash
streamlit run app.py --server.port 8502
```

---

## 📜 License

This project is built for educational purposes as part of an AI/ML internship project.

---

*Made with ❤️ using LangChain + Groq + Streamlit*
