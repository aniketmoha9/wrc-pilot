import React, { useState, useEffect } from 'react';
import { Button, TextInput } from '@carbon/react';
import ReactMarkdown from 'react-markdown';
import { OpenAPI } from '../../client/core/OpenAPI';
import './RallyCoachChat.scss';

// === Backend endpoint (non-streaming) ===
const API_URL = `${OpenAPI.BASE}/api/v1/agent-builder/chat`; // WRC environment API endpoint

// Your deployed agent ID - replace with your actual agent ID
const DEFAULT_AGENT_ID = '22cb357b-82a2-4826-b1ca-3db8b0680b8f';

// Leave blank to let backend create the first thread
const DEFAULT_THREAD_ID = '735d6945-f11f-43b3-b458-1ed288158ee9';

interface Message {
  type: 'user' | 'assistant';
  text: string;
}

function RallyCoachChat() {
  const [agentId, setAgentId] = useState(DEFAULT_AGENT_ID);
  const [threadId, setThreadId] = useState(DEFAULT_THREAD_ID);
  const [showConfig, setShowConfig] = useState(false);
  const [question, setQuestion] = useState('');
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);

  // Send handler (accepts optional preset text)
  const handleSendQuestion = async (text?: string) => {
    if (loading) return;
    const finalQuestion = (text ?? question).trim();
    if (!finalQuestion || !agentId.trim()) return;

    setLoading(true);
    setMessages((prev: Message[]) => [...prev, { type: 'user', text: finalQuestion }]);
    setQuestion('');

    const params = new URLSearchParams({
      query: finalQuestion,
      agent_id: agentId,
      ...(threadId.trim() ? { thread_id: threadId } : {}),
    }).toString();

    try {
      const res = await fetch(`${API_URL}?${params}`, { method: 'GET' });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();

      if (data.thread_id && data.thread_id !== threadId) {
        setThreadId(data.thread_id);
      }

      const answer =
        typeof data.response === 'string' && data.response.trim()
          ? data.response
          : '(empty reply)';
      setMessages((prev: Message[]) => [...prev, { type: 'assistant', text: answer }]);
    } catch (err) {
      console.error(err);
      setMessages((prev: Message[]) => [
        ...prev,
        { type: 'assistant', text: 'Sorry, something went wrong.' },
      ]);
    } finally {
      setLoading(false);
    }
  };

  // Press Enter to send
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        handleSendQuestion();
      }
    };
    const input = document.getElementById('chat-input');
    input?.addEventListener('keydown', onKey);
    return () => input?.removeEventListener('keydown', onKey);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [question, agentId, threadId, loading]);

  return (
    <div className="rally-coach-chat-container">
      <div className="chat-header">
        <div className="config-toggle" onClick={() => setShowConfig(!showConfig)}>
          <span>⚙️ Settings</span>
        </div>

        {showConfig && (
          <div className="id-inputs">
            <TextInput
              id="agent-id-input"
              labelText="Agent ID (required)"
              placeholder="Enter Agent ID…"
              value={agentId}
              onChange={(e: React.ChangeEvent<HTMLInputElement>) => setAgentId(e.target.value)}
            />
            <TextInput
              id="thread-id-input"
              labelText="Thread ID (optional)"
              placeholder="Enter Thread ID…"
              value={threadId}
              onChange={(e: React.ChangeEvent<HTMLInputElement>) => setThreadId(e.target.value)}
            />
          </div>
        )}

        <div className="get-started">Get started by asking a question</div>
        <div className="see-examples">See some examples:</div>
      </div>

      {/* Example prompts */}
      <div className="example-questions-container column">
        <div
          className="example-question"
          onClick={() =>
            handleSendQuestion('What is a stage in rally racing?')
          }
        >
          <div className="example-question-text">
            What is a stage in rally racing?
          </div>
          <span className="example-question-arrow">→</span>
        </div>
        <div
          className="example-question"
          onClick={() => handleSendQuestion('Give me the palmares of latest Rally')}
        >
          <div className="example-question-text">Give me the palmares of latest Rally</div>
          <span className="example-question-arrow">→</span>
        </div>
        <div
          className="example-question"
          onClick={() => handleSendQuestion('How do rally drivers use handbrake techniques?')}
        >
          <div className="example-question-text">How do rally drivers use handbrake techniques?</div>
          <span className="example-question-arrow">→</span>
        </div>
        <div
          className="example-question"
          onClick={() => handleSendQuestion('Explain the difference between tarmac and gravel rally setups')}
        >
          <div className="example-question-text">Explain the difference between tarmac and gravel rally setups</div>
          <span className="example-question-arrow">→</span>
        </div>
      </div>

      {/* Chat messages */}
      <div className="chat-box">
        {messages.map((m, i) => (
          <div
            key={i}
            className={`message ${m.type === 'user' ? 'user-message' : 'assistant-message'}`}
          >
            <div className="message-text">
              {m.type === 'assistant' ? <ReactMarkdown>{m.text}</ReactMarkdown> : m.text}
            </div>
          </div>
        ))}
        {loading && (
          <div className="message assistant-message loading-message">
            <div className="loading-spinner" />
          </div>
        )}
      </div>

      {/* Input bar */}
      <div className="chat-input-container">
        <TextInput
          id="chat-input"
          labelText=""
          placeholder="Enter your question and press Enter or click Send…"
          value={question}
          onChange={(e: React.ChangeEvent<HTMLInputElement>) => setQuestion(e.target.value)}
          disabled={loading}
        />
        <Button
          kind="primary"
          onClick={() => handleSendQuestion()}
          disabled={loading || !question.trim() || !agentId.trim()}
        >
          {loading ? 'Sending…' : 'Send'}
        </Button>
      </div>
    </div>
  );
}

export default RallyCoachChat;
