"""
ai_explain.py
-------------
Section 3G of the challenge: use one LLM API to turn the *already
calculated* Python/Pandas results into a short, plain-English business
explanation. Pandas performs all the real analysis; the AI only writes
the narrative summary.

This module uses the Anthropic Claude API. The API key is NEVER hard
coded — it is read from the ANTHROPIC_API_KEY environment variable
(rule 7 of the challenge). If no key is available, a clear offline
fallback summary is generated instead so the project still runs end to
end without manual changes (rule 9).
"""

import os
import json


def _build_prompt(stats: dict, traffic: dict, distance: dict, combined: dict,
                   insights: list) -> str:
    return f"""
You are a business analyst. Turn the following pre-calculated food-delivery
analytics results into a short, clear explanation (5-8 sentences) for a
non-technical operations manager. Do not invent new numbers — only explain
the ones given. Be concise and business-focused.

BASIC STATS:
{json.dumps(stats, indent=2)}

Q1 - AVERAGE DELIVERY TIME BY TRAFFIC CONDITION:
{json.dumps(traffic, indent=2)}

Q2 - DISTANCE vs TIME:
{json.dumps(distance, indent=2)}

Q3 - TOP WEATHER+TRAFFIC COMBINATIONS BY DELIVERY TIME:
{json.dumps(combined, indent=2)}

BUSINESS INSIGHTS ALREADY IDENTIFIED:
{json.dumps(insights, indent=2)}
""".strip()


def _offline_fallback(stats: dict, traffic: dict, insights: list) -> str:
    """A deterministic, no-API-key-needed explanation used as a safe fallback."""
    worst_traffic = max(traffic, key=traffic.get)
    lines = [
        f"Across {stats['total_deliveries']:,} deliveries, the average delivery "
        f"time is {stats['avg_delivery_time_min']} minutes over an average "
        f"distance of {stats['avg_distance_km']} km.",
        f"The slowest deliveries happen during '{worst_traffic}' traffic "
        f"conditions, which should be the top priority for operational "
        f"improvements such as smarter routing or rider reallocation.",
    ]
    lines.extend(insights[:3])
    return " ".join(lines)


def generate_ai_explanation(stats: dict, traffic: dict, distance: dict,
                             combined: dict, insights: list) -> str:
    """
    Calls the Anthropic API if ANTHROPIC_API_KEY is set; otherwise returns
    a deterministic offline explanation so the project always runs.
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY")

    if not api_key:
        return (
            "[Offline fallback used - set ANTHROPIC_API_KEY to enable live AI "
            "explanation]\n\n" + _offline_fallback(stats, traffic, insights)
        )

    try:
        import anthropic

        client = anthropic.Anthropic(api_key=api_key)
        prompt = _build_prompt(stats, traffic, distance, combined, insights)

        response = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text

    except Exception as e:
        return (
            f"[AI call failed: {e}. Falling back to offline explanation]\n\n"
            + _offline_fallback(stats, traffic, insights)
        )
