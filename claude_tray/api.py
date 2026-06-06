"""
Fetches usage data from the Anthropic API.

Endpoint: GET /v1/usage  (requires API key with usage:read permission)
Docs: https://docs.anthropic.com/en/api/usage
"""

import json
import urllib.request
import urllib.error
from datetime import datetime, timezone


ANTHROPIC_API_BASE = "https://api.anthropic.com"
ANTHROPIC_VERSION  = "2023-06-01"


class ClaudeUsageClient:
    def __init__(self, api_key: str | None):
        self.api_key = api_key or ""

    # ------------------------------------------------------------------
    # Public
    # ------------------------------------------------------------------

    def fetch_usage(self) -> dict:
        """
        Returns a dict with keys:
          total_requests, total_tokens, input_tokens, output_tokens,
          estimated_cost_usd, model_breakdown (list), error (str|None)
        """
        if not self.api_key or not self.api_key.startswith("sk-ant-"):
            return self._error("No valid API key configured. Open Settings to add one.")

        try:
            raw = self._get_usage_this_month()
            return self._parse(raw)
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            try:
                msg = json.loads(body).get("error", {}).get("message", body)
            except Exception:
                msg = body[:120]
            return self._error(f"HTTP {exc.code}: {msg}")
        except Exception as exc:
            return self._error(str(exc))

    # ------------------------------------------------------------------
    # Private
    # ------------------------------------------------------------------

    def _get_usage_this_month(self) -> dict:
        """
        Calls /v1/usage with start_time = first of this month.
        Falls back to /v1/usage without date filter if that fails.
        """
        now = datetime.now(timezone.utc)
        start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        start_ts = start.strftime("%Y-%m-%dT%H:%M:%SZ")

        url = f"{ANTHROPIC_API_BASE}/v1/usage?start_time={start_ts}"
        return self._request(url)

    def _request(self, url: str) -> dict:
        req = urllib.request.Request(
            url,
            headers={
                "x-api-key": self.api_key,
                "anthropic-version": ANTHROPIC_VERSION,
                "content-type": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def _parse(self, raw: dict) -> dict:
        """
        Parse the /v1/usage response into our internal format.
        The API returns usage grouped by model.
        """
        # The /v1/usage endpoint returns an object like:
        # { "data": [ { "model": "...", "usage": { "input_tokens": N, "output_tokens": N }, "request_count": N }, ... ] }
        data = raw.get("data", [])

        total_input  = 0
        total_output = 0
        total_reqs   = 0
        breakdown    = []

        for entry in data:
            model   = entry.get("model", "unknown")
            usage   = entry.get("usage", {})
            inp     = usage.get("input_tokens", 0)
            out     = usage.get("output_tokens", 0)
            reqs    = entry.get("request_count", 0)

            total_input  += inp
            total_output += out
            total_reqs   += reqs

            breakdown.append({
                "model":         model,
                "input_tokens":  inp,
                "output_tokens": out,
                "requests":      reqs,
            })

        # Sort by request count desc
        breakdown.sort(key=lambda x: x["requests"], reverse=True)

        total_tokens = total_input + total_output
        cost = self._estimate_cost(breakdown)

        return {
            "total_requests":     total_reqs,
            "input_tokens":       total_input,
            "output_tokens":      total_output,
            "total_tokens":       total_tokens,
            "estimated_cost_usd": cost,
            "model_breakdown":    breakdown,
            "fetched_at":         datetime.now(timezone.utc).isoformat(),
            "error":              None,
        }

    @staticmethod
    def _estimate_cost(breakdown: list[dict]) -> float:
        """
        Rough cost estimate based on public Anthropic pricing (per-million tokens).
        Prices as of June 2026 — update MODEL_PRICES as needed.
        """
        MODEL_PRICES = {
            # model substring → (input $/M, output $/M)
            "opus-4":     (15.00, 75.00),
            "sonnet-4":   (3.00,  15.00),
            "haiku-4":    (0.80,  4.00),
            "opus-3":     (15.00, 75.00),
            "sonnet-3-5": (3.00,  15.00),
            "haiku-3":    (0.25,  1.25),
        }
        DEFAULT_PRICE = (3.00, 15.00)

        total = 0.0
        for entry in breakdown:
            model = entry["model"].lower()
            price = DEFAULT_PRICE
            for key, p in MODEL_PRICES.items():
                if key in model:
                    price = p
                    break
            total += (entry["input_tokens"]  / 1_000_000) * price[0]
            total += (entry["output_tokens"] / 1_000_000) * price[1]

        return round(total, 4)

    @staticmethod
    def _error(msg: str) -> dict:
        return {
            "total_requests": 0, "input_tokens": 0, "output_tokens": 0,
            "total_tokens": 0, "estimated_cost_usd": 0.0,
            "model_breakdown": [], "fetched_at": None,
            "error": msg,
        }
