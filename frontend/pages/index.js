import { useState } from "react";

export default function Home() {
  const [mode, setMode] = useState("simple");
  
  return (
    <div style={{ padding: 24, fontFamily: "Inter, Arial" }}>
      <h1>Quantum in Your Pocket — Demo</h1>
      <div>
        <button onClick={() => setMode("simple")}>Simple Mode</button>
        <button onClick={() => setMode("advanced")}>Advanced Mode</button>
      </div>
      {mode === "simple" ? <SimpleMode /> : <AdvancedMode />}
    </div>
  );
}

function SimpleMode() {
  const [url, setUrl] = useState("");
  const [text, setText] = useState("");
  const [summary, setSummary] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSummarize() {
    if (!url && !text) {
      setError("Please provide either a URL or text to summarize");
      return;
    }

    setLoading(true);
    setError("");
    setSummary("");

    try {
      const apiBase = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";
      const res = await fetch(`${apiBase}/api/summarize`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          url: url || null,
          text: text || null,
          sentences: 3
        })
      });

      if (!res.ok) {
        throw new Error(`HTTP error! status: ${res.status}`);
      }

      const data = await res.json();
      setSummary(data.summary || "No summary available");
    } catch (err) {
      console.error("Error:", err);
      setError(`Error: ${err.message}. Make sure the backend server is running on port 8000.`);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{ marginTop: 20 }}>
      <h2>Simple Mode</h2>
      <div style={{ marginBottom: 10 }}>
        <input
          style={{ width: "60%", padding: 8, marginBottom: 10 }}
          placeholder="Paste URL"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
        />
      </div>
      <div style={{ marginBottom: 10 }}>
        <textarea
          rows={8}
          cols={80}
          style={{ padding: 8 }}
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Or paste text to summarize"
        />
      </div>
      <button
        onClick={handleSummarize}
        disabled={loading}
        style={{ padding: "8px 16px", marginBottom: 10 }}
      >
        {loading ? "Working..." : "Summarize"}
      </button>
      
      {error && (
        <div style={{ background: "#ffebee", color: "#c62828", padding: 12, marginTop: 12, borderRadius: 4 }}>
          {error}
        </div>
      )}
      
      {summary && (
        <div style={{ background: "#f6f6f6", padding: 12, marginTop: 12, borderRadius: 4 }}>
          <strong>Summary:</strong>
          <p>{summary}</p>
        </div>
      )}
    </div>
  );
}

function AdvancedMode() {
  return (
    <div style={{ marginTop: 20 }}>
      <h2>Advanced Mode — Quantum Demo</h2>
      <a href="/advanced">
        <button style={{ padding: "8px 16px" }}>Open Advanced Demo Page</button>
      </a>
    </div>
  );
}
