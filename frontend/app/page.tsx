
"use client";

import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import { Shell } from "@/components/shell";
import {
  ArrowUp,
  Sparkles,
  FileText,
  ShieldCheck,
  Loader2,
} from "lucide-react";

const API =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

type Citation = {
  citation_id: string;
  filename: string;
  page: number | null;
  text: string;
};

type Message = {
  role: "user" | "assistant";
  content: string;
  citations?: Citation[];
  grounded?: boolean;
};

const suggestions = [
  "Summarize the system architecture in my documents",
  "What are the API authentication requirements?",
  "Explain the deployment and CI/CD workflow",
];

export default function Home() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function ask(q = question) {
    if (!q.trim() || busy) return;

    setMessages((m) => [
      ...m,
      { role: "user", content: q },
    ]);

    setQuestion("");
    setBusy(true);
    setError("");

    try {
      const r = await fetch(`${API}/api/ask`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          question: q,
          top_k: 5,
        }),
      });

      const d = await r.json();

      if (!r.ok) {
        throw new Error(d.detail || "Request failed");
      }

      setMessages((m) => [
        ...m,
        {
          role: "assistant",
          content: d.answer,
          citations: d.citations,
          grounded: d.grounded,
        },
      ]);
    } catch (e) {
      setError(
        e instanceof Error
          ? e.message
          : "API unavailable"
      );
    } finally {
      setBusy(false);
    }
  }

  return (
    <Shell>
      <section className="page-wrap chat-page">

        {/* Hero Section */}
        <div className="hero">
          <div className="eyebrow">
            <Sparkles size={14} />
            YOUR ENGINEERING KNOWLEDGE, CONNECTED
          </div>

          <h1>
            Answers are already
            <br />
            <span>in your documents.</span>
          </h1>

          <p>
            Ask complex engineering questions. Kagaz finds
            relevant passages, reranks them, and answers
            with traceable sources.
          </p>
        </div>

        {/* Suggestions */}
        {messages.length === 0 ? (
          <div className="suggestions">
            <label>TRY ASKING</label>

            <div>
              {suggestions.map((s, i) => (
                <button
                  key={s}
                  onClick={() => ask(s)}
                >
                  <small>
                    0{i + 1}
                  </small>

                  {s}

                  <ArrowUp size={15} />
                </button>
              ))}
            </div>
          </div>
        ) : (
          /* Conversation */
          <div className="conversation">

            {messages.map((m, i) => (
              <article
                className={`message ${m.role}`}
                key={i}
              >
                <div className="message-avatar">
                  {m.role === "assistant" ? (
                    <Sparkles size={16} />
                  ) : (
                    "Y"
                  )}
                </div>

                <div className="message-body">
                  <label>
                    {m.role === "assistant"
                      ? "KAGAZ"
                      : "YOU"}
                  </label>

                  {/* Markdown Answer Renderer */}
                  {m.role === "assistant" ? (
                    <div className="markdown-content">
                      <ReactMarkdown
                        remarkPlugins={[remarkGfm]}
                      >
                        {m.content}
                      </ReactMarkdown>
                    </div>
                  ) : (
                    <p>{m.content}</p>
                  )}

                  {/* Citations */}
                  {m.citations && (
                    <div className="citations">
                      <b>
                        <ShieldCheck size={14} />
                        SOURCES · {m.citations.length}
                      </b>

                      {m.citations.map((c) => (
                        <details key={c.citation_id}>
                          <summary>
                            <em>
                              [{c.citation_id}]
                            </em>

                            <FileText size={14} />

                            {c.filename}

                            <span>
                              p. {c.page ?? "—"}
                            </span>
                          </summary>

                          <p>{c.text}</p>
                        </details>
                      ))}
                    </div>
                  )}

                  {/* Citation Validation */}
                  {m.grounded && (
                    <small className="verified">
                      <ShieldCheck size={13} />
                      Citations validated
                    </small>
                  )}
                </div>
              </article>
            ))}

            {/* Loading State */}
            {busy && (
              <div className="thinking">
                <Loader2 className="spin" />
                Searching, reranking and composing...
              </div>
            )}
          </div>
        )}

        {/* Error Message */}
        {error && (
          <div className="error">
            {error}. Check backend and Qdrant status.
          </div>
        )}

        {/* Question Composer */}
        <div className="composer">
          <label>
            ✧　ASK YOUR KNOWLEDGE BASE
          </label>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              ask();
            }}
          >
            <textarea
              value={question}
              onChange={(e) =>
                setQuestion(e.target.value)
              }
              onKeyDown={(e) => {
                if (
                  e.key === "Enter" &&
                  !e.shiftKey
                ) {
                  e.preventDefault();
                  ask();
                }
              }}
              placeholder="Ask a question about your engineering documents..."
              rows={2}
            />

            <button
              disabled={!question.trim() || busy}
            >
              <ArrowUp size={19} />
            </button>
          </form>

          <small>
            <ShieldCheck size={13} />
            Responses grounded in your indexed sources

            <span>
              Shift + Enter for new line
            </span>
          </small>
        </div>

        {/* Feature Strip */}
        <div className="feature-strip">
          <span>
            01　 Hybrid retrieval
            <small>BM25 + vector search</small>
          </span>

          <span>
            02　 Neural reranking
            <small>Cross-encoder scoring</small>
          </span>

          <span>
            03　 Grounded answers
            <small>Verifiable citations</small>
          </span>
        </div>

      </section>
    </Shell>
  );
}
