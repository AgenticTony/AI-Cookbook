using System.Text;
using System.Text.Json;
using Microsoft.Extensions.Configuration;

namespace Api.Services;

public class LlmService(HttpClient httpClient, IConfiguration configuration)
{
    private const string AnthropicApiVersion = "2023-06-01";
    private const string ApiUrl = "https://api.anthropic.com/v1/messages";

    public async Task<ChatResponse> ChatAsync(ChatRequest request)
    {
        var apiKey = configuration["ANTHROPIC_API_KEY"];
        if (string.IsNullOrEmpty(apiKey))
        {
            throw new InvalidOperationException("ANTHROPIC_API_KEY is not configured");
        }

        var requestBody = new
        {
            model = "claude-sonnet-4-20250514",
            max_tokens = request.MaxTokens ?? 4096,
            temperature = request.Temperature ?? 0.7,
            messages = request.Messages.Select(m => new
            {
                role = m.Role,
                content = m.Content
            }).ToArray()
        };

        var json = JsonSerializer.Serialize(requestBody);
        var httpRequest = new HttpRequestMessage(HttpMethod.Post, ApiUrl);
        httpRequest.Headers.Add("x-api-key", apiKey);
        httpRequest.Headers.Add("anthropic-version", AnthropicApiVersion);
        httpRequest.Content = new StringContent(json, Encoding.UTF8, "application/json");

        try
        {
            var response = await httpClient.SendAsync(httpRequest);
            response.EnsureSuccessStatusCode();

            var responseBody = await response.Content.ReadAsStringAsync();
            var result = JsonSerializer.Deserialize<AnthropicResponse>(responseBody, new JsonSerializerOptions
            {
                PropertyNameCaseInsensitive = true
            });

            if (result?.Content == null || result.Content.Count == 0)
            {
                throw new InvalidOperationException("Empty response from Claude");
            }

            var text = result.Content[0].Text;

            return new ChatResponse
            {
                Content = text,
                Model = result.Model,
                TokensUsed = new TokenUsage
                {
                    Input = result.Usage.InputTokens,
                    Output = result.Usage.OutputTokens,
                    Total = result.Usage.InputTokens + result.Usage.OutputTokens
                },
                CostEstimate = CalculateCost(result.Usage.InputTokens, result.Usage.OutputTokens)
            };
        }
        catch (HttpRequestException ex)
        {
            throw new InvalidOperationException("Failed to reach Anthropic API", ex);
        }
    }

    private static decimal CalculateCost(int inputTokens, int outputTokens)
    {
        // Claude Sonnet 4.6 pricing (per 1M tokens)
        const decimal inputCostPerM = 3.0m;
        const decimal outputCostPerM = 15.0m;

        var inputCost = (inputTokens / 1_000_000m) * inputCostPerM;
        var outputCost = (outputTokens / 1_000_000m) * outputCostPerM;

        return inputCost + outputCost;
    }

    private class AnthropicResponse
    {
        public string Id { get; set; } = string.Empty;
        public string Model { get; set; } = string.Empty;
        public UsageInfo Usage { get; set; } = new();
        public List<ContentBlock> Content { get; set; } = new();
    }

    private class UsageInfo
    {
        public int InputTokens { get; set; }
        public int OutputTokens { get; set; }
    }

    private class ContentBlock
    {
        public string Type { get; set; } = "text";
        public string Text { get; set; } = string.Empty;
    }
}
