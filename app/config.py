from dataclasses import dataclass

@dataclass(frozen=True)
class RateLimitRule:
    max_requests: int
    window_seconds: int

# Project-wide rules (can be tuned easily)
READ_RULE = RateLimitRule(max_requests=10, window_seconds=30)   # 10 cada 30s
LOGIN_RULE = RateLimitRule(max_requests=3, window_seconds=60)   # 3 por minuto