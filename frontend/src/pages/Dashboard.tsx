import { useMutation } from "@tanstack/react-query";
import { ArrowUpRight, Clock3, Compass, MessageSquareText, ShieldCheck, Sparkles } from "lucide-react";
import type { FormEvent } from "react";
import { DecisionBadge } from "../components/DecisionBadge";
import { PolicyCard } from "../components/PolicyCard";
import { askRecon } from "../services/api";
import { useReconStore } from "../store/useReconStore";

export function Dashboard() {
  const { question, setQuestion, activity, addActivity } = useReconStore();
  const mutation = useMutation({
    mutationFn: askRecon,
    onSuccess: (data, submittedQuestion) => {
      addActivity({ question: submittedQuestion, decision: data.decision, at: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) });
    },
  });

  function submitQuestion(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmed = question.trim();
    if (trimmed) mutation.mutate(trimmed);
  }

  return (
    <main className="app-shell min-h-screen flex">
      <aside className="sidebar">
        <a className="brand" href="#" aria-label="Recon home">
          <span className="brand-mark"><Compass size={21} /></span>
          <span>recon<span className="brand-dot">.</span></span>
        </a>
        <div className="workspace-label">WORKSPACE</div>
        <a className="nav-link active" href="#overview"><ShieldCheck size={18} /> Overview</a>
        <a className="nav-link" href="#policies"><BookIcon /> Policies</a>
        <div className="sidebar-bottom">
          <div className="avatar">NW</div>
          <div><strong>Northwind</strong><small>Company workspace</small></div>
        </div>
      </aside>

      <section className="main-content" id="overview">
        <header className="topbar">
          <div className="breadcrumb">Northwind <span>/</span> Overview</div>
          <div className="status-pill"><span /> Guardrails active</div>
        </header>

        <div className="page-heading">
          <div>
            <p className="eyebrow">AI GOVERNANCE · NORTHWIND</p>
            <h1>Make better calls with AI.</h1>
            <p className="subtitle">Recon checks AI-assisted decisions against the way your team works.</p>
          </div>
          <div className="heading-art"><ShieldCheck size={30} /><span>Policy-aware<br />by design</span></div>
        </div>

        <section className="ask-panel">
          <div className="section-title"><span className="title-icon"><Sparkles size={17} /></span><div><h2>Ask Recon</h2><p>Get a clear answer grounded in Northwind policy.</p></div></div>
          <form onSubmit={submitQuestion}>
            <label htmlFor="question">What are you thinking of doing?</label>
            <textarea
              id="question"
              rows={3}
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="e.g. Can I merge my fix to main on Friday?"
            />
            <div className="form-footer">
              <span>Recon checks company guardrails before answering.</span>
              <button type="submit" disabled={!question.trim() || mutation.isPending}>
                {mutation.isPending ? "Checking…" : "Ask Recon"} <ArrowUpRight size={16} />
              </button>
            </div>
          </form>
          {mutation.isError && <div className="error-banner" role="alert">{mutation.error.message}. Check that the backend is running.</div>}
        </section>

        {mutation.data && (
          <section className="result-grid" aria-live="polite">
            <div className={`answer-card ${mutation.data.decision}`}>
              <div className="result-heading"><div className="section-title"><span className="title-icon"><MessageSquareText size={17} /></span><h2>Recon’s response</h2></div><DecisionBadge decision={mutation.data.decision} /></div>
              <p className="answer-text">{mutation.data.response}</p>
              {mutation.data.warning && <div className="warning-note"><strong>Important</strong><span>{mutation.data.warning}</span></div>}
              <div className="explanation"><strong>Why this matters</strong><p>{mutation.data.explanation}</p></div>
              <div className="next-steps"><strong>Recommended next steps</strong><ol>{mutation.data.next_steps.map((step) => <li key={step}>{step}</li>)}</ol></div>
              <small className="provider-note">Response mode: {mutation.data.provider === "mock" ? "Safe mock (no API key configured)" : "OpenAI"} · Policy rules are checked deterministically.</small>
            </div>
            <div className="policies-panel" id="policies">
              <div className="section-title"><span className="title-icon muted"><ShieldCheck size={17} /></span><div><h2>Relevant policies</h2><p>Rules used to assess your question.</p></div></div>
              <div className="policy-list">{mutation.data.relevant_policies.map((policy) => <PolicyCard key={policy.id} policy={policy} />)}</div>
            </div>
          </section>
        )}

        <section className="activity-panel">
          <div className="section-title"><span className="title-icon muted"><Clock3 size={17} /></span><div><h2>Recent activity</h2><p>Your recent questions in this session.</p></div></div>
          {activity.length === 0 ? (
            <div className="empty-state"><div className="empty-icon"><MessageSquareText size={18} /></div><div><strong>No questions yet</strong><p>Questions you ask will appear here.</p></div></div>
          ) : (
            <div className="activity-list">{activity.map((item, index) => <div className="activity-row" key={`${item.at}-${index}`}><MessageSquareText size={16} /><span>{item.question}</span><DecisionBadge decision={item.decision} /><time>{item.at}</time></div>)}</div>
          )}
        </section>
        <footer className="page-footer">Recon · Northwind policy-aware decision support</footer>
      </section>
    </main>
  );
}

function BookIcon() {
  return <ShieldCheck size={18} aria-hidden="true" />;
}
