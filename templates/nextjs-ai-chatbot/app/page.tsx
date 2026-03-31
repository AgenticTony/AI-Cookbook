import Chat from "@/components/chat";

export default function Home() {
  return (
    <main className="flex min-h-screen flex-col">
      <header className="border-b px-6 py-4">
        <h1 className="text-xl font-semibold">Claude AI Chatbot</h1>
        <p className="text-sm text-muted-foreground">
          Powered by Claude Sonnet 4.6
        </p>
      </header>
      <Chat />
    </main>
  );
}
