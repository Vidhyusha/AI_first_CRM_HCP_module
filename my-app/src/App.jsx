import React, { useState } from "react";

export default function App() {
  const [message, setMessage] = useState("");

  const [form, setForm] = useState({
    doctor_name: "",
    product_name: "",
    interaction_type: "",
    interaction_date: "",
    summary: "",
  });

  const [chat, setChat] = useState([]);

  const API = "http://127.0.0.1:8000/chat";

  const sendMessage = async () => {
    if (!message.trim()) return;

    setChat((prev) => [...prev, { role: "user", text: message }]);

    const res = await fetch(API, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    });

    const data = await res.json();

    const tool = data?.response?.tool_used;
    const result = data?.response?.data;

    setChat((prev) => [
      ...prev,
      { role: "bot", text: `🧠 Tool used: ${tool}` },
    ]);

    // =========================
    // LOG TOOL
    // =========================
    if (tool === "log") {
      const d = result?.data || result;

      if (d) {
        setForm({
          doctor_name: d.doctor_name || "",
          product_name: d.product_name || "",
          interaction_type: d.interaction_type || "",
          interaction_date: d.interaction_date || "",
          summary: d.summary || "",
        });

        setChat((prev) => [
          ...prev,
          {
            role: "bot",
            text: `🧾 Interaction logged for ${d.doctor_name}`,
          },
        ]);
      }
    }

    // =========================
    // EDIT TOOL
    // =========================
    else if (tool === "edit") {
      const d = result?.updated_fields || {};

      setForm((prev) => ({ ...prev, ...d }));

      setChat((prev) => [
        ...prev,
        {
          role: "bot",
          text: "✏️ Interaction updated successfully",
        },
      ]);
    }

    // =========================
    // HISTORY TOOL (CLEAN CARDS)
    // =========================
    else if (tool === "history") {
      const list = result?.data || [];

      setChat((prev) => [
        ...prev,
        {
          role: "bot",
          type: "history",
          data: list,
        },
      ]);
    }

    // =========================
    // SUGGEST TOOL (CLEAN CARDS)
    // =========================
    else if (tool === "suggest") {
      const text = result?.recommendations || result;

      const cleaned = String(text)
        .split(/\d\.\s|\n\d\.\s/)
        .filter(Boolean);

      setChat((prev) => [
        ...prev,
        {
          role: "bot",
          type: "suggest",
          data: cleaned,
        },
      ]);
    }

    // =========================
    // FOLLOW TOOL
    // =========================
    else if (tool === "follow") {
      setChat((prev) => [
        ...prev,
        {
          role: "bot",
          text: `📅 ${result?.message || "Follow-up scheduled"}`,
        },
      ]);
    }

    setMessage("");
  };

  return (
    <div style={container}>
      {/* LEFT FORM */}
      <div style={leftPanel}>
        <h2>🧾 CRM INTERACTION FORM</h2>

        <FormField
          label="Doctor Name"
          value={form.doctor_name}
          onChange={(v) => setForm({ ...form, doctor_name: v })}
        />

        <FormField
          label="Product Name"
          value={form.product_name}
          onChange={(v) => setForm({ ...form, product_name: v })}
        />

        <FormField
          label="Interaction Type"
          value={form.interaction_type}
          onChange={(v) => setForm({ ...form, interaction_type: v })}
        />

        <FormField
          label="Interaction Date"
          value={form.interaction_date}
          onChange={(v) => setForm({ ...form, interaction_date: v })}
        />

        <div>
          <label style={labelStyle}>Summary</label>
          <textarea
            value={form.summary}
            onChange={(e) =>
              setForm({ ...form, summary: e.target.value })
            }
            style={{ ...input, height: 120 }}
          />
        </div>
      </div>

      {/* RIGHT CHAT */}
      <div style={rightPanel}>
        <h2>🤖 AI ASSISTANT</h2>

        <div style={chatBox}>
          {chat.map((c, i) => (
            <div key={i} style={msg(c.role)}>

              {/* USER */}
              {c.role === "user" && <div>{c.text}</div>}

              {/* SIMPLE BOT TEXT */}
              {c.role === "bot" && c.text && !c.type && (
                <div>{c.text}</div>
              )}

              {/* HISTORY CARDS */}
              {c.type === "history" && (
                <div>
                  <h3>📊 Interaction History</h3>

                  {c.data.map((item, idx) => (
                    <div key={idx} style={card}>
                      <p><b>Doctor:</b> {item.doctor_name}</p>
                      <p><b>Product:</b> {item.product_name}</p>
                      <p><b>Type:</b> {item.interaction_type}</p>
                      <p><b>Summary:</b> {item.summary}</p>
                    </div>
                  ))}
                </div>
              )}

              {/* SUGGEST CARDS */}
              {c.type === "suggest" && (
                <div>
                  <h3>🤖 AI Suggestions</h3>

                  {c.data.map((item, idx) => (
                    <div key={idx} style={card}>
                      <b>{idx + 1}.</b> {item}
                    </div>
                  ))}
                </div>
              )}

            </div>
          ))}
        </div>

        {/* INPUT */}
        <div style={inputRow}>
          <input
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            placeholder="Type command..."
            style={chatInput}
          />
          <button onClick={sendMessage} style={button}>
            Send
          </button>
        </div>
      </div>
    </div>
  );
}

/* =========================
   FORM FIELD
========================= */
function FormField({ label, value, onChange }) {
  return (
    <div style={{ marginBottom: 15 }}>
      <label style={labelStyle}>{label}</label>
      <input
        value={value}
        onChange={(e) => onChange(e.target.value)}
        style={input}
      />
    </div>
  );
}

/* =========================
   STYLES
========================= */

const container = {
  display: "flex",
  height: "100vh",
  fontFamily: "Arial",
  background: "#f5f6f8",
};

const leftPanel = {
  flex: 1,
  padding: 25,
  borderRight: "1px solid #ddd",
  background: "#fff",
};

const rightPanel = {
  flex: 1,
  padding: 25,
  display: "flex",
  flexDirection: "column",
};

const chatBox = {
  flex: 1,
  border: "1px solid #ddd",
  padding: 10,
  overflowY: "auto",
  background: "#fff",
};

const inputRow = {
  display: "flex",
  marginTop: 10,
};

const chatInput = {
  flex: 1,
  padding: 10,
  border: "1px solid #ccc",
};

const button = {
  padding: "10px 15px",
  background: "#007bff",
  color: "white",
  border: "none",
};

const input = {
  width: "100%",
  padding: 10,
  border: "1px solid #ccc",
  borderRadius: 5,
  marginTop: 5,
};

const labelStyle = { fontSize: 13, color: "#444" };

const msg = (role) => ({
  marginBottom: 10,
  padding: 8,
  background: role === "user" ? "#e3f2fd" : "#f1f1f1",
  borderRadius: 5,
});

const card = {
  background: "#ffffff",
  border: "1px solid #ddd",
  padding: 10,
  marginTop: 10,
  borderRadius: 8,
  boxShadow: "0 1px 3px rgba(0,0,0,0.1)",
};