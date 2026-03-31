"use client";

import { useChat } from "@ai-sdk/react";
import Message from "./message";
import ChatInput from "./chat-input";

export default function Chat() {
  const { messages, input, handleInputChange, sendMessage, stop, status } = useChat({
    api: "/api/chat",
    initialMessages: [],
  });

  const isLoading = status === "streaming" || status === "submitted";

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (input.trim()) {
      sendMessage({ text: input });
    }
  };

  return (
    <div className="flex flex-1 flex-col">
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 ? (
          <div className="flex h-full items-center justify-center text-muted-foreground">
            <p>Start a conversation with Claude...</p>
          </div>
        ) : (
          messages.map((message) => (
            <Message key={message.id} message={message} />
          ))
        )}
      </div>

      <div className="border-t p-4">
        <ChatInput
          input={input}
          handleInputChange={handleInputChange}
          handleSubmit={handleSubmit}
          stop={stop}
          isLoading={isLoading}
        />
      </div>
    </div>
  );
}
