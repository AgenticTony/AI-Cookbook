import type { UIMessage } from "ai";

interface MessageProps {
  message: UIMessage;
}

export default function Message({ message }: MessageProps) {
  const isUser = message.role === "user";

  // Extract text from message parts (AI SDK v6)
  const content = message.parts
    ?.map((part) => (part.type === "text" ? part.text : ""))
    .join("") || "";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
      <div
        className={`max-w-[80%] rounded-lg px-4 py-2 ${
          isUser
            ? "bg-primary text-primary-foreground"
            : "bg-muted"
        }`}
      >
        <p className="whitespace-pre-wrap break-words text-sm">
          {content}
        </p>
      </div>
    </div>
  );
}
