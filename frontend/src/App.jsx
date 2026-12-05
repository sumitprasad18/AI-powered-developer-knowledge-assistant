import { useEffect, useRef, useState } from "react";
import { BrainCircuit, FileText, Upload, MessageSquare, LogOut, Send, Trash2, Sparkles, LoaderCircle, BookOpen } from "lucide-react";
import api from "./api";

export default function App() {
  const [token, setToken] = useState(localStorage.getItem("devmind_token"));
  const [mode, setMode] = useState("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [documents, setDocuments] = useState([]);
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const fileRef = useRef(null);

  async function loadDocuments() {
    try { const { data } = await api.get("/api/documents"); setDocuments(data); }
    catch (e) { setError(e.response?.data?.detail || "Could not load documents."); }
  }
  useEffect(() => { if (token) loadDocuments(); }, [token]);

  async function authenticate(e) {
    e.preventDefault(); setError(""); setBusy(true);
    try {
      if (mode === "register") await api.post("/api/auth/register", { email, password });
      const { data } = await api.post("/api/auth/login", { email, password });
      localStorage.setItem("devmind_token", data.access_token); setToken(data.access_token);
    } catch (e) { setError(e.response?.data?.detail || "Authentication failed."); }
    finally { setBusy(false); }
  }

  function logout() {
    localStorage.removeItem("devmind_token"); setToken(null); setDocuments([]); setMessages([]);
  }

  async function uploadFile(e) {
    const file = e.target.files?.[0]; if (!file) return;
    setBusy(true); setError("");
    const form = new FormData(); form.append("file", file);
    try { await api.post("/api/documents/upload", form); await loadDocuments(); }
    catch (e) { setError(e.response?.data?.detail || "Upload failed."); }
    finally { setBusy(false); e.target.value = ""; }
  }

  async function deleteDocument(id) {
    if (!confirm("Delete this document and its indexed chunks?")) return;
    try { await api.delete(`/api/documents/${id}`); await loadDocuments(); }
    catch (e) { setError(e.response?.data?.detail || "Delete failed."); }
  }

  async function ask(e) {
    e.preventDefault(); if (!question.trim()) return;
    const q = question.trim(); setQuestion(""); setMessages((m) => [...m, { role: "user", content: q }]);
    setBusy(true); setError("");
    try {
      const { data } = await api.post("/api/chat/ask", { question: q, top_k: 5 });
      setMessages((m) => [...m, { role: "assistant", content: data.answer, sources: data.sources }]);
    } catch (e) {
      setError(e.response?.data?.detail || "Could not generate an answer.");
      setMessages((m) => [...m, { role: "assistant", content: "I couldn't complete that request. Check the error message above and try again." }]);
    } finally { setBusy(false); }
  }

  if (!token) return (
    <main className="auth-shell">
      <section className="auth-card">
        <div className="brand-mark"><BrainCircuit size={27}/></div>
        <p className="eyebrow">YOUR TECHNICAL KNOWLEDGE BASE</p>
        <h1>Think deeper.<br/><span>Find answers faster.</span></h1>
        <p className="muted">Upload your technical PDFs and ask questions grounded in your own documents.</p>
        <form onSubmit={authenticate} className="auth-form">
          <label>Email<input type="email" required value={email} onChange={e=>setEmail(e.target.value)} placeholder="you@example.com"/></label>
          <label>Password<input type="password" minLength="8" required value={password} onChange={e=>setPassword(e.target.value)} placeholder="At least 8 characters"/></label>
          <button className="primary full" disabled={busy}>{busy ? "Please wait..." : mode === "login" ? "Sign in" : "Create account"}</button>
        </form>
        <p className="switch-mode">{mode === "login" ? "New to AI Knowledge Assistant?" : "Already have an account?"} <button onClick={()=>setMode(mode === "login" ? "register" : "login")}>{mode === "login" ? "Create an account" : "Sign in"}</button></p>
        {error && <p className="error">{error}</p>}
      </section>
    </main>
  );

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand"><div className="brand-mark"><BrainCircuit size={23}/></div><span>AI Knowledge Assistant<span className="brand-ai"> AI</span></span></div>
        <div className="side-label">WORKSPACE</div>
        <button className="nav-item active"><MessageSquare size={17}/> Knowledge chat</button>
        <button className="nav-item" onClick={()=>fileRef.current?.click()}><Upload size={17}/> Add documents</button>
        <div className="sidebar-bottom"><div className="user-chip"><div className="avatar">{email?.[0]?.toUpperCase() || "D"}</div><span>{email || "Your account"}</span></div><button className="icon-button" title="Sign out" onClick={logout}><LogOut size={17}/></button></div>
      </aside>

      <main className="main-area">
        <header className="topbar"><div><p className="eyebrow">PERSONAL KNOWLEDGE WORKSPACE</p><h2>Knowledge assistant</h2></div><div className="status-pill"><span/> Workspace ready</div></header>
        {error && <div className="error-banner">{error}<button onClick={()=>setError("")}>Dismiss</button></div>}
        <div className="workspace">
          <section className="chat-panel">
            <div className="chat-heading"><div className="assistant-avatar"><Sparkles size={19}/></div><div><strong>AI Knowledge Assistant</strong><p className="muted small">Answers grounded in your uploaded documents</p></div></div>
            <div className="messages">
              {messages.length === 0 ? <div className="welcome">
                <div className="welcome-icon"><BrainCircuit size={30}/></div><p className="eyebrow">WELCOME TO AI KNOWLEDGE ASSISTANT</p><h1>Your documents.<br/><span>One conversation.</span></h1>
                <p className="muted">Upload a technical PDF, then ask a question. I'll retrieve relevant passages and cite their source pages.</p>
                <div className="suggestions"><button onClick={()=>setQuestion("Summarize the key concepts in my uploaded documents.")}>Summarize my documents <span>↗</span></button><button onClick={()=>setQuestion("Explain the most important technical concepts in simple terms.")}>Explain key concepts <span>↗</span></button></div>
              </div> : messages.map((m,i)=><div className={`message ${m.role}`} key={i}><div className="message-role">{m.role === "assistant" ? "AI KNOWLEDGE ASSISTANT" : "YOU"}</div><div className="message-content">{m.content}</div>{m.sources?.length > 0 && <div className="sources"><strong><BookOpen size={14}/> Sources</strong>{m.sources.map((s,j)=><div className="source" key={j}><FileText size={14}/><span>{s.filename} · Page {s.page_number}</span></div>)}</div>}</div>)}
              {busy && <div className="thinking"><LoaderCircle className="spin" size={17}/> Working on your request…</div>}
            </div>
            <form className="composer" onSubmit={ask}><input value={question} onChange={e=>setQuestion(e.target.value)} placeholder="Ask a question about your documents…" disabled={busy}/><button className="send-button" disabled={busy || !question.trim()} aria-label="Send question"><Send size={18}/></button></form>
            <p className="disclaimer">AI-generated answers can be inaccurate. Verify important information against the cited source.</p>
          </section>

          <aside className="documents-panel">
            <div className="panel-title"><div><p className="eyebrow">YOUR LIBRARY</p><h3>Documents <span>{documents.length}</span></h3></div><button className="icon-button" onClick={()=>fileRef.current?.click()} title="Upload PDF"><Upload size={17}/></button></div>
            <input ref={fileRef} type="file" accept="application/pdf,.pdf" hidden onChange={uploadFile}/>
            <button className="upload-zone" onClick={()=>fileRef.current?.click()} disabled={busy}><Upload size={21}/><strong>Add a PDF</strong><span>Click to browse · 20 MB max</span></button>
            <div className="document-list">{documents.length === 0 ? <div className="empty-docs"><FileText size={24}/><p>No documents yet</p><span>Upload your first PDF to begin.</span></div> : documents.map(d=><div className="document-item" key={d.id}><div className="pdf-icon"><FileText size={18}/></div><div className="doc-meta"><strong title={d.filename}>{d.filename}</strong><span>{d.page_count} pages · {d.status}</span></div><button className="icon-button delete-button" title="Delete document" onClick={()=>deleteDocument(d.id)}><Trash2 size={15}/></button></div>)}</div>
            <div className="privacy-note"><span className="lock-dot"/> Your documents are private to your account.</div>
          </aside>
        </div>
      </main>
    </div>
  );
}
