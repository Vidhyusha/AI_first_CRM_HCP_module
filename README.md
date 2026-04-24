# AI-Powered CRM Assistant (LangGraph + LLM)

## Overview
This project is an AI-powered CRM assistant built for the Life Sciences domain.  
It automates common CRM tasks using LangGraph and a Large Language Model (LLM).

Users can give input in natural language, and the system automatically performs the correct action.

---

## Features

The system supports 5 main operations:

1. Log Interaction  
   Records doctor meetings and discussions  

2. Edit Interaction  
   Updates or modifies existing records  

3. View History  
   Retrieves past interactions  

4. Suggest Action  
   Provides next-step recommendations  

5. Schedule Follow-up  
   Plans future interactions  

---

## Architecture

User Input → Agent Node → Tool Node → Output

- Agent Node:
  Uses LLM to decide which tool to use based on user input

- Tool Node:
  Executes the selected function and returns the result

---

## How It Works

1. User enters input (example: "I met Dr Rao and discussed product X")
2. Agent decides the correct tool (log)
3. Tool executes the action
4. Output is returned

---

## Tech Stack

- Python
- LangGraph
- LangChain (Groq LLM)
- FastAPI
- React (Frontend)

---

## Setup Instructions

1. Clone the repository
git clone <your-repo-url>
cd project-folder

2. Install dependencies
pip install -r requirements.txt

3. Add API Key in config.py
GROQ_API_KEY = "your_api_key"
MODEL = "your_model_name"

4. Run backend
uvicorn app.main:app --reload

5. Run frontend
npm install
npm start

---

## Example Inputs

"I met Dr Rao and discussed product X" → Log  
"Update previous interaction" → Edit  
"Show previous interactions" → History  
"What should I do next?" → Suggest  
"Schedule a follow-up for next week" → Follow-up  

---

## Sample Output

{
  "status": "success",
  "tool_used": "log",
  "data": "Interaction stored successfully"
}

---

## Key Learnings

- Using LLMs for decision-making
- Building AI agents with LangGraph
- Connecting AI with real-world CRM workflows

---

## Limitations

- LLM may sometimes misclassify input
- No long-term memory (stateless system)

---

## Future Improvements

- Add database storage
- Add memory support
- Improve accuracy of tool selection

---

## Conclusion

This project shows how AI agents can automate CRM workflows and improve efficiency.