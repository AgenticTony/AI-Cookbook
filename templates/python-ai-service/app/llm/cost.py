"""Token counting and cost tracking."""

import re
from collections import Counter
from dataclasses import dataclass, field


def estimate_tokens(text: str) -> int:
    """Estimate token count using character-based heuristic.

    Claude uses ~4 chars per token for English text.
    This is a rough estimate; actual counts may vary.
    """
    return len(text) // 4


def count_tokens_claude(text: str) -> int:
    """More accurate token estimation using word patterns.

    Based on Claude's tokenizer behavior:
    - ~4 chars per token on average
    - Punctuation and numbers count separately
    - Words with special chars may split differently
    """
    # Count words (rough approximation)
    words = re.findall(r"\w+|[^\w\s]", text)
    # Most tokens are ~4 chars or single special chars
    return sum(len(w) // 4 + 1 for w in words)


@dataclass
class CostTracker:
    """Track token usage and costs across requests."""

    total_tokens: int = field(default=0)
    total_cost_usd: float = field(default=0.0)
    request_count: int = field(default=0)
    _model_usage: Counter = field(default_factory=Counter)

    def track(self, tokens: int, cost: float, model: str = "unknown") -> None:
        """Record usage from a request."""
        self.total_tokens += tokens
        self.total_cost_usd += cost
        self.request_count += 1
        self._model_usage[model] += 1

    def get_stats(self) -> dict:
        """Get current usage statistics."""
        avg_tokens_per_request = (
            self.total_tokens / self.request_count if self.request_count > 0 else 0
        )
        avg_cost_per_request = (
            self.total_cost_usd / self.request_count if self.request_count > 0 else 0
        )
        return {
            "total_tokens": self.total_tokens,
            "total_cost_usd": round(self.total_cost_usd, 4),
            "request_count": self.request_count,
            "avg_tokens_per_request": round(avg_tokens_per_request, 0),
            "avg_cost_per_request": round(avg_cost_per_request, 4),
            "model_usage": dict(self._model_usage),
        }

    def reset(self) -> None:
        """Reset all statistics."""
        self.total_tokens = 0
        self.total_cost_usd = 0.0
        self.request_count = 0
        self._model_usage.clear()
