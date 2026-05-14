import { Send } from "lucide-react";
import { useState } from "react";

import { Button } from "@/components/ui/button";

export function AssistantPage() {
  const [messages, setMessages] = useState(["Hello. Ask about loan readiness, documents, alerts, or transactions."]);
  const [input, setInput] = useState("");

  function send() {
    if (!input.trim()) return;
    setMessages((current) => [...current, input, "Streaming response prepared by secure orchestration layer..."]);
    setInput("");
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">AI chat assistant</h1>
        <p className="mt-1 text-sm text-muted-foreground">Context-aware banking support with streaming response support.</p>
      </div>
      <section className="flex min-h-[560px] flex-col rounded-md border border-border bg-background">
        <div className="flex-1 space-y-3 overflow-auto p-4">
          {messages.map((message, index) => (
            <div key={`${message}-${index}`} className="max-w-2xl rounded-md bg-muted px-3 py-2 text-sm">
              {message}
            </div>
          ))}
        </div>
        <div className="flex gap-2 border-t border-border p-3">
          <input
            className="h-10 flex-1 rounded-md border border-border px-3 text-sm"
            value={input}
            onChange={(event) => setInput(event.target.value)}
            placeholder="Ask a secure banking question"
          />
          <Button onClick={send}><Send className="mr-2 h-4 w-4" />Send</Button>
        </div>
      </section>
    </div>
  );
}
