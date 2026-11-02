import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { motion, AnimatePresence } from "framer-motion";
import { ArrowLeft, Bot, Send, Sparkles, User } from "lucide-react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import api from "../services/api";
import "./AiAssistant.css";

const easeLux = [0.22, 1, 0.36, 1];

const SUGGESTIONS = [
  "What should I eat before a workout?",
  "Suggest a high-protein breakfast",
  "Am I eating enough fiber today?",
  "Help me plan tomorrow's meals",
];

export default function AiAssistant() {
  const navigate = useNavigate();

  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");
  const [conversationId, setConversationId] = useState(null);

  const scrollRef = useRef(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({
      top: scrollRef.current.scrollHeight,
      behavior: "smooth",
    });
  }, [messages, sending]);

  async function sendMessage(text) {
    const trimmed = text.trim();

    if (!trimmed || sending) return;

    setError("");
    setInput("");

    setMessages((prev) => [
      ...prev,
      { role: "user", content: trimmed },
    ]);

    setSending(true);

    try {
      const response = await api.post("/api/ai/chat", {
        message: trimmed,
        conversation_id: conversationId,
      });

      const reply =
        response.data?.response ||
        "Sorry, I didn't get a response back.";

      if (response.data?.conversation_id) {
        setConversationId(response.data.conversation_id);
      }

      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: reply },
      ]);
    } catch (err) {
      console.error("AI chat error:", err);

      setError(
        err?.response?.data?.detail ||
          "Couldn't reach your AI assistant."
      );

      setMessages((prev) => prev.slice(0, -1));
    } finally {
      setSending(false);
    }
  }

  function handleSubmit(e) {
    e.preventDefault();
    sendMessage(input);
  }

  return (
    <div className="assistant-page">
      <div className="ambient-orb ambient-orb-a" aria-hidden="true" />
      <div className="ambient-orb ambient-orb-b" aria-hidden="true" />

      <div className="assistant-shell">

        {/* HEADER */}
        <header className="assistant-header">
          <button
            type="button"
            className="back-button"
            onClick={() => navigate("/dashboard")}
          >
            <ArrowLeft size={16} />
            Dashboard
          </button>

          <div className="assistant-heading">
            <div className="assistant-avatar">
              <Bot size={20} />
            </div>

            <div>
              <span className="assistant-kicker">
                <span className="kicker-dot" />
                AI Nutrition Coach
              </span>

              <h1>Your nutrition assistant</h1>
            </div>
          </div>

          <div className="assistant-spacer" />
        </header>

        {/* MESSAGES */}
        <div className="assistant-scroll" ref={scrollRef}>
          {messages.length === 0 ? (
            <div className="assistant-empty">
              <div className="empty-icon">
                <Sparkles size={26} />
              </div>

              <h2>Ask me anything about your nutrition</h2>

              <p>
                I know your profile, targets and diet plan — ask about
                meals, swaps, or how to hit your goals today.
              </p>

              <div className="suggestion-grid">
                {SUGGESTIONS.map((s) => (
                  <button
                    key={s}
                    type="button"
                    className="suggestion-chip"
                    onClick={() => sendMessage(s)}
                    disabled={sending}
                  >
                    {s}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="message-list">
              <AnimatePresence initial={false}>
                {messages.map((msg, i) => (
                  <motion.div
                    key={i}
                    className={`message-row ${msg.role}`}
                    initial={{ opacity: 0, y: 12 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.4, ease: easeLux }}
                  >
                    <div className="message-icon">
                      {msg.role === "user" ? (
                        <User size={14} />
                      ) : (
                        <Bot size={14} />
                      )}
                    </div>

                    <div className="message-bubble">
                      {msg.role === "assistant" ? (
                        <div className="markdown-content">
                          <ReactMarkdown
                            remarkPlugins={[remarkGfm]}
                          >
                            {msg.content}
                          </ReactMarkdown>
                        </div>
                      ) : (
                        msg.content
                      )}
                    </div>
                  </motion.div>
                ))}
              </AnimatePresence>

              {sending && (
                <motion.div
                  className="message-row assistant"
                  initial={{ opacity: 0, y: 12 }}
                  animate={{ opacity: 1, y: 0 }}
                >
                  <div className="message-icon">
                    <Bot size={14} />
                  </div>

                  <div className="message-bubble typing">
                    <span />
                    <span />
                    <span />
                  </div>
                </motion.div>
              )}
            </div>
          )}

          {error && (
            <div className="assistant-error">
              {error}
            </div>
          )}
        </div>

        {/* INPUT */}
        <form
          className="assistant-input-bar"
          onSubmit={handleSubmit}
        >
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about your meals, macros, or goals..."
            disabled={sending}
          />

          <button
            type="submit"
            disabled={sending || !input.trim()}
          >
            <Send size={16} />
          </button>
        </form>
      </div>
    </div>
  );
}