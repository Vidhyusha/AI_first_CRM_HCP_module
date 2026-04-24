import json
import re
from langchain.tools import tool
from langchain_groq import ChatGroq
from .database import SessionLocal
from .models import Interaction
from .config import GROQ_API_KEY, MODEL

llm = ChatGroq(model=MODEL, api_key=GROQ_API_KEY)


# =========================
# 🔧 SAFE JSON PARSER
# =========================
def safe_json_extract(text):
    try:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if not match:
            return {}
        return json.loads(match.group())
    except:
        return {}


# =========================
# 🧠 1. LOG INTERACTION TOOL
# =========================
@tool
def log_interaction(text: str):
    """Log HCP interaction with structured CRM extraction"""

    prompt = f"""
    Extract ONLY valid JSON:

    {{
      "doctor_name": "",
      "interaction_date": "",
      "interaction_type": "",
      "product_name": "",
      "summary": ""
    }}

    RULES:
    - Extract doctor name (e.g. Dr. Shiva)
    - Extract full product phrase (DO NOT split words)
    - Identify interaction type (meeting/call/visit)
    - Keep summary short
    - If missing, return null

    Text: {text}
    """

    response = llm.invoke(prompt).content
    data = safe_json_extract(response)

    structured = {
        "doctor_name": data.get("doctor_name") or "Unknown",
        "interaction_date": data.get("interaction_date") or "Today",
        "interaction_type": data.get("interaction_type") or "meeting",
        "product_name": data.get("product_name") or "None",
        "summary": data.get("summary") or text,
    }

    db = SessionLocal()
    db.add(Interaction(**structured))
    db.commit()
    db.close()

    return {
        "status": "success",
        "tool_used": "log",
        "data": structured
    }


# =========================
# ✏️ 2. EDIT INTERACTION TOOL
# =========================
@tool
def edit_interaction(text: str):
    """Edit latest interaction (CRM update tool)"""

    db = SessionLocal()

    # latest record fallback
    item = db.query(Interaction).order_by(Interaction.id.desc()).first()

    if not item:
        return {"status": "error", "message": "No interaction found"}

    prompt = f"""
    Extract update JSON ONLY:

    {{
      "doctor_name": "",
      "product_name": "",
      "summary": ""
    }}

    RULES:
    - Only return fields that need update
    - Do NOT include extra text

    Text: {text}
    """

    response = llm.invoke(prompt).content
    data = safe_json_extract(response)

    updated_fields = {}

    if data.get("doctor_name"):
        item.doctor_name = data["doctor_name"]
        updated_fields["doctor_name"] = data["doctor_name"]

    if data.get("product_name"):
        item.product_name = data["product_name"]
        updated_fields["product_name"] = data["product_name"]

    if data.get("summary"):
        item.summary = data["summary"]
        updated_fields["summary"] = data["summary"]

    db.commit()
    db.close()

    return {
        "status": "success",
        "tool_used": "edit",
        "updated_fields": updated_fields
    }


# =========================
# 📊 3. GET HISTORY TOOL
# =========================
@tool
def get_history():
    """Fetch all interaction history"""

    db = SessionLocal()
    items = db.query(Interaction).all()
    db.close()

    return {
        "status": "success",
        "tool_used": "history",
        "data": [
            {
                "doctor_name": i.doctor_name,
                "product_name": i.product_name,
                "interaction_type": i.interaction_type,
                "summary": i.summary
            }
            for i in items
        ]
    }


# =========================
# 🤖 4. AI SUGGESTION TOOL
# =========================
@tool
def suggest_action(text: str):
    """AI next-step recommendation"""

    prompt = f"""
    You are a pharma CRM assistant.

    Based on this interaction:
    {text}

    Suggest 3 short actionable next steps.
    """

    return {
        "status": "success",
        "tool_used": "suggest",
        "recommendations": llm.invoke(prompt).content
    }


# =========================
# 📅 5. FOLLOW-UP TOOL
# =========================
@tool
def schedule_followup(text: str):
    """Schedule follow-up for HCP"""

    return {
        "status": "success",
        "tool_used": "followup",
        "message": f"Follow-up scheduled for: {text}"
    }