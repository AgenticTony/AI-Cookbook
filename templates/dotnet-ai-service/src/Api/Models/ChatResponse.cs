namespace Api.Models;

public class ChatResponse
{
    public string Content { get; set; } = string.Empty;
    public string Model { get; set; } = string.Empty;
    public TokenUsage TokensUsed { get; set; } = new();
    public decimal CostEstimate { get; set; }
}

public class TokenUsage
{
    public int Input { get; set; }
    public int Output { get; set; }
    public int Total { get; set; }
}
