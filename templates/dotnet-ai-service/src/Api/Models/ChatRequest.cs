namespace Api.Models;

public class ChatRequest
{
    public List<Message> Messages { get; set; } = new();
    public int? MaxTokens { get; set; }
    public double? Temperature { get; set; }
    public string? SystemPrompt { get; set; }
}

public class Message
{
    public string Role { get; set; } = "user"; // "user" or "assistant"
    public string Content { get; set; } = string.Empty;
}
