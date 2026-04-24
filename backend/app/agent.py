from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq
from .tools import (
    log_interaction,
    edit_interaction,
    get_history,
    suggest_action,
    schedule_followup,
)
from .config import GROQ_API_KEY, MODEL

llm = ChatGroq(model=MODEL, api_key=GROQ_API_KEY)


# =========================
# TOOL MAP
# =========================
tools = {
    "log": log_interaction,
    "edit": edit_interaction,
    "history": get_history,
    "suggest": suggest_action,
    "follow": schedule_followup,
}


# =========================
# 🧠 AGENT NODE (DECISION)
# =========================
def agent_node(state):
    user_input = state["input"]

    prompt = f"""
You are a strict CRM routing system.

You MUST choose EXACTLY one tool.

TOOLS:
- log → only for meeting, met doctor, discussed, visited
- edit → only for update, change, modify, correct previous data
- history → only for fetch past interactions
- suggest → ONLY for advice, recommendation, next steps, what should I do
- follow → only for scheduling follow-up

IMPORTANT RULES:
- If sentence contains "what should I do", "next step", "recommend" → suggest
- If sentence contains "update/change/edit" → edit
- If sentence contains "met/meeting/discussed" → log
- If sentence contains "history/show previous" → history

Return ONLY one word:
log OR edit OR history OR suggest OR follow

Input: {user_input}
"""
    try:
        decision = llm.invoke(prompt).content.strip().lower()
    except:
        decision = "log"

    if decision not in tools:
        decision = "log"

    return {
        "input": user_input,
        "tool": decision
    }


# =========================
# ⚙️ TOOL EXECUTION NODE
# =========================
def tool_node(state):
    tool_name = state["tool"]
    user_input = state["input"]

    try:
        tool_func = tools.get(tool_name)

        # =========================
        # FIX: StructuredTool handling
        # =========================
        if tool_name == "history":
            result = tool_func.invoke({})   # no input

        else:
            result = tool_func.invoke(user_input)

        return {
            "output": {
                "status": "success",
                "tool_used": tool_name,
                "data": result
            }
        }

    except Exception as e:
        return {
            "output": {
                "status": "error",
                "tool_used": tool_name,
                "message": str(e)
            }
        }


# =========================
# GRAPH BUILD
# =========================
def build_graph():
    graph = StateGraph(dict)

    graph.add_node("agent", agent_node)
    graph.add_node("tool", tool_node)

    graph.set_entry_point("agent")
    graph.add_edge("agent", "tool")
    graph.add_edge("tool", END)

    return graph.compile()


graph = build_graph()


# =========================
# MAIN API FUNCTION
# =========================
def run_agent(user_input: str):
    result = graph.invoke({"input": user_input})
    return result["output"]