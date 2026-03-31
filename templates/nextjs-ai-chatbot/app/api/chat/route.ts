import { anthropic } from "@ai-sdk/anthropic";
import { streamText } from "ai";
import { toUIMessageStreamResponse } from "@ai-sdk/react";

export const runtime = "edge";

export async function POST(req: Request) {
  try {
    const { messages } = await req.json();

    if (!messages || !Array.isArray(messages)) {
      return new Response("Invalid messages", { status: 400 });
    }

    const result = streamText({
      model: anthropic("claude-sonnet-4.6"),
      messages,
      temperature: 0.7,
      maxTokens: 4096,
    });

    return toUIMessageStreamResponse(result.stream);
  } catch (error) {
    console.error("Chat API error:", error);
    return new Response(
      JSON.stringify({ error: "Failed to process chat request" }),
      { status: 500, headers: { "Content-Type": "application/json" } }
    );
  }
}
