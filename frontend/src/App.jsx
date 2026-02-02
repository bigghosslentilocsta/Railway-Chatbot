import { useMemo, useState } from "react";
import { SendHorizontal } from "lucide-react";
import Sidebar from "./components/Sidebar";
import ChatWindow from "./components/ChatWindow";
import SyncButton from "./components/SyncButton";
import { sendChat, syncNow } from "./lib/api";

export default function App() {
  const [files, setFiles] = useState([]);
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content:
        "Welcome to Railway Chat Bot. Sync your PDFs and ask me anything about them.",
    },
  ]);
  const [question, setQuestion] = useState("");
  const [syncing, setSyncing] = useState(false);
  const [sending, setSending] = useState(false);
  const [sourceUrl, setSourceUrl] = useState("");

  const canSend = question.trim().length > 0 && !sending;

  const handleSync = async () => {
    setSyncing(true);
    try {
      const data = await syncNow(sourceUrl);
      setFiles(data.synced_files || []);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: `Sync complete. Indexed ${data.indexed_chunks} chunks.`,
        },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: "Sync failed. Please check the source URL and try again.",
        },
      ]);
    } finally {
      setSyncing(false);
    }
  };

  const handleSend = async () => {
    if (!canSend) return;
    const q = question.trim();
    setQuestion("");
    setMessages((prev) => [...prev, { role: "user", content: q }]);
    setSending(true);
    try {
      const data = await sendChat(q);
      let answer = data.answer || "";
      answer = answer.replace(/<think>.*?<\/think>/gs, "").trim();
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: answer },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: "Chat failed. Please try again in a moment.",
        },
      ]);
    } finally {
      setSending(false);
    }
  };

  const headerGlow = useMemo(
    () =>
      "relative before:absolute before:-inset-0.5 before:rounded-3xl before:bg-gradient-to-r before:from-owl-500/20 before:to-night-400/20 before:blur-lg",
    []
  );

  return (
    <div className="min-h-screen night-gradient">
      <div className="max-w-7xl mx-auto px-4 py-6 md:py-10">
        <div className={`${headerGlow} mb-6`}>
          <div className="glass rounded-3xl px-6 py-5 flex flex-col md:flex-row md:items-center md:justify-between gap-4">
            <div>
              <h1 className="text-2xl md:text-3xl font-semibold">
                Railway Chat Bot
              </h1>
              <p className="text-xs text-white/50">
                -by Punnam Pavan Kumar
              </p>
            </div>
            <div className="flex items-center gap-3">
              <input
                value={sourceUrl}
                onChange={(e) => setSourceUrl(e.target.value)}
                placeholder="Paste source URL..."
                className="w-full md:w-80 rounded-full bg-white/5 border border-white/10 px-4 py-2 text-sm outline-none focus:border-owl-500/60"
              />
              <SyncButton onClick={handleSync} loading={syncing} />
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-[280px_1fr] gap-6">
          <Sidebar files={files} />

          <div className="flex flex-col gap-4">
            <ChatWindow messages={messages} />
            <div className="glass rounded-2xl p-4 flex items-center gap-2">
              <input
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                placeholder="Ask a question about the synced PDFs..."
                className="flex-1 bg-transparent outline-none text-sm"
                onKeyDown={(e) => e.key === "Enter" && handleSend()}
              />
              <button
                onClick={handleSend}
                disabled={!canSend}
                className="inline-flex items-center gap-2 rounded-full bg-owl-500/30 px-4 py-2 text-sm font-medium text-owl-500 border border-owl-500/40 hover:bg-owl-500/40 transition disabled:opacity-50"
              >
                <SendHorizontal size={16} />
                Send
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
