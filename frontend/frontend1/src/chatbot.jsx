
import React, { useState, useEffect, useRef } from "react";

const BASE =
  import.meta.env.VITE_API_BASE_URL ||
  "http://127.0.0.1:8000";

const QUESTIONS = [
  "What is PCOS?",
  "What are the common symptoms of PCOS?",
  "How is PCOS diagnosed?",
  "How does PCOS affect menstrual cycles?",
  "Can healthy eating and exercise help with PCOS?",
  "When should I consult a doctor about PCOS?"
];

const WELCOME = {
  role: "assistant",
  content:
    "Hello! I'm your PCOS Health Assistant. 🌸\n\n" +
    "I'm here to help you understand PCOS, its symptoms, " +
    "hormonal changes and healthy lifestyle habits.\n\n" +
    "You can ask me questions and explore information " +
    "supported by medical references.\n\n" +
    "How can I help you today?",
  sources: []
};

function MessageText({ content }) {
  return (
    <div className="chat-message-text">
      {String(content)
        .split(/(\*\*[^*]+\*\*)/g)
        .map((part, index) =>
          part.startsWith("**") && part.endsWith("**")
            ? <strong key={index}>{part.slice(2, -2)}</strong>
            : <React.Fragment key={index}>{part}</React.Fragment>
        )}
    </div>
  );
}

function safeURL(value) {
  try {
    const url = new URL(value);
    return url.protocol === "https:" ? url.href : null;
  } catch {
    return null;
  }
}

export default function Chatbot() {

  const [messages, setMessages] = useState([WELCOME]);
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const bottomRef = useRef(null);
  const requestRef = useRef(null);
  const busyRef = useRef(false);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth",
      block: "nearest"
    });
  }, [messages, loading]);

  useEffect(() => {
    return () => requestRef.current?.abort();
  }, []);

  async function sendMessage(text) {

    const userQuestion = text.trim();

    if (!userQuestion || busyRef.current) return;

    if (userQuestion.length > 1000) {
      setError("Please keep your question under 1000 characters.");
      return;
    }

    busyRef.current = true;

    setMessages(previous => [
      ...previous,
      {
        role: "user",
        content: userQuestion
      }
    ]);

    setQuestion("");
    setError("");
    setLoading(true);

    const controller = new AbortController();

    requestRef.current = controller;

    const timer = setTimeout(
      () => controller.abort(),
      180000
    );

    try {

      const response = await fetch(
        `${BASE}/api/chatbot/ask`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            question: userQuestion
          }),
          signal: controller.signal
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          "The assistant is temporarily unavailable."
        );
      }

      if (typeof data.answer !== "string") {
        throw new Error(
          "An answer could not be prepared."
        );
      }

      const rawSources =
        data.unique_sources || data.sources || [];

      const uniqueSources = [
        ...new Map(
          rawSources
            .filter(source => safeURL(source.url))
            .map(source => [source.url, source])
        ).values()
      ];

      setMessages(previous => [
        ...previous,
        {
          role: "assistant",
          content: data.answer,
          sources: uniqueSources
        }
      ]);

    } catch (err) {

      console.error("Chat assistant error:", err);

      if (err.name === "AbortError") {
        setError(
          "The answer is taking longer than expected. " +
          "Please try again."
        );
      } else {
        setError(
          "We couldn't prepare your answer right now. " +
          "Please try again in a moment."
        );
      }

    } finally {

      clearTimeout(timer);

      busyRef.current = false;
      requestRef.current = null;

      setLoading(false);
    }
  }

  function clearChat() {

    if (busyRef.current) return;

    setMessages([WELCOME]);
    setQuestion("");
    setError("");
  }

  return (

    <div className="chatbot-page">

      <span className="eyebrow">
        WOMEN'S HEALTH / KNOWLEDGE & SUPPORT
      </span>

      <h1>PCOS Health Assistant</h1>

      <p className="chatbot-intro">
        Understand your health, explore your questions
        and learn more about PCOS in simple language.
      </p>

      <div className="chat-tech-grid">

        <div className="chat-tech-card">
          <span>✦</span>
          <div>
            <small>UNDERSTAND YOUR HEALTH</small>
            <strong>PCOS Awareness</strong>
          </div>
        </div>

        <div className="chat-tech-card">
          <span>◈</span>
          <div>
            <small>YOUR QUESTIONS</small>
            <strong>Simple Answers</strong>
          </div>
        </div>

        <div className="chat-tech-card">
          <span>▤</span>
          <div>
            <small>MEDICAL INFORMATION</small>
            <strong>WHO &amp; NIH</strong>
          </div>
        </div>

        <div className="chat-tech-card">
          <span>◎</span>
          <div>
            <small>EVERYDAY WELLNESS</small>
            <strong>Health Education</strong>
          </div>
        </div>

      </div>

      <div className="chat-layout">

        {/* Left sidebar */}

        <aside className="chat-sidebar">

          <div className="chat-sidebar-icon">✿</div>

          <h2>Let's talk about PCOS.</h2>

          <p>
            Every woman's health journey is different.
            Explore common symptoms, hormonal health,
            lifestyle habits and questions you may want
            to discuss with your doctor.
          </p>

          <div className="chat-sidebar-divider" />

          <h3>Suggested questions</h3>

          {QUESTIONS.map((item, index) => (

            <button
              type="button"
              className="chat-suggestion"
              key={index}
              disabled={loading}
              onClick={() => sendMessage(item)}
            >
              <span>{item}</span>
              <span>↗</span>
            </button>

          ))}

          <div className="chat-sidebar-divider" />

          <div className="chat-safety">

            <strong>Your health comes first</strong>

            <p>
              This assistant provides general health
              information. It cannot diagnose PCOS,
              prescribe medicines or replace advice
              from a qualified healthcare professional.
            </p>

          </div>

        </aside>

        {/* Main chatbot */}

        <section className="chat-window">

          <div className="chat-header">

            <div className="chat-avatar large">✦</div>

            <div className="chat-header-info">

              <h3>PCOS Care AI</h3>

              <small>
                Your PCOS health information assistant
              </small>

            </div>

            <button
              type="button"
              className="chat-clear"
              disabled={loading}
              onClick={clearChat}
            >
              ↻ Clear chat
            </button>

          </div>

          {/* Conversation */}

          <div
            className="chat-messages"
            role="log"
            aria-live="polite"
          >

            {messages.map((message, index) => (

              <div
                key={index}
                className={`chat-row ${message.role}`}
              >

                {message.role === "assistant" && (
                  <div className="chat-avatar">✦</div>
                )}

                <div className="chat-bubble">

                  <div className="chat-sender">

                    {message.role === "assistant"
                      ? "PCOS Health Assistant"
                      : "You"}

                  </div>

                  <MessageText content={message.content} />

                  {/* Medical references */}

                  {message.sources?.length > 0 && (

                    <div className="chat-references">

                      <div className="chat-reference-title">
                        ▤ Medical references
                      </div>

                      {message.sources.map((source, i) => (

                        <a
                          key={i}
                          href={safeURL(source.url)}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="chat-source"
                        >

                          <span>
                            {source.organization ||
                              source.title ||
                              "Medical reference"}
                          </span>

                          <span>↗</span>

                        </a>

                      ))}

                    </div>

                  )}

                </div>

                {message.role === "user" && (

                  <div className="chat-avatar user-avatar">
                    U
                  </div>

                )}

              </div>

            ))}

            {/* Loading animation */}

            {loading && (

              <div className="chat-row assistant">

                <div className="chat-avatar">✦</div>

                <div className="chat-bubble">

                  <div className="chat-sender">
                    PCOS Health Assistant
                  </div>

                  <div className="chat-thinking">

                    <span />
                    <span />
                    <span />

                  </div>

                  <small>
                    Preparing your answer...
                  </small>

                </div>

              </div>

            )}

            <div ref={bottomRef} />

          </div>

          {/* Error message */}

          {error && (

            <div className="chat-error" role="alert">
              {error}
            </div>

          )}

          {/* Input area */}

          <form
            className="chat-composer"
            onSubmit={event => {
              event.preventDefault();
              sendMessage(question);
            }}
          >

            <div className="chat-input-row">

              <textarea
                aria-label="Your PCOS question"
                value={question}
                maxLength={1000}
                placeholder="What would you like to know about PCOS?"
                disabled={loading}
                rows={2}
                onChange={event =>
                  setQuestion(event.target.value)
                }
                onKeyDown={event => {

                  if (
                    event.key === "Enter" &&
                    !event.shiftKey &&
                    !event.nativeEvent.isComposing
                  ) {
                    event.preventDefault();
                    sendMessage(question);
                  }

                }}
              />

              <button
                type="submit"
                className="chat-send"
                disabled={loading || !question.trim()}
                aria-label="Send question"
              >
                {loading ? "..." : "➤"}
              </button>

            </div>

            <div className="chat-composer-info">

              <small>
                Please avoid sharing personal medical records.
              </small>

              <small>
                {question.length}/1000
              </small>

            </div>

          </form>

          <div className="chat-footer-note">
            AI-generated information may contain errors.
            For health education only · Not a medical diagnosis.
          </div>

        </section>

      </div>

    </div>

  );
}
