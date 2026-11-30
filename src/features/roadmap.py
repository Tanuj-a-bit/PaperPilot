"""PhD Research Roadmap Generator.
Transforms literature search results into an evolutionary, pedagogical PhD reading path.
"""

import json
import re
from src.llm.gemini_client import generate

def generate_phd_roadmap(topic: str, papers: list[dict]) -> dict:
    """
    Takes fetched paper metadata and organizes them into 4 structured PhD stages:
    1. Foundations (Prerequisites / Seminal papers)
    2. Core Paradigms (Baselines and standard methods)
    3. Advanced & Recent Extensions (SOTA improvements)
    4. Frontier & Open Research Gaps (Unsolved PhD-level directions)
    """
    if not papers:
        return {}

    papers_info = []
    for idx, p in enumerate(papers):
        papers_info.append({
            "index": idx,
            "title": p.get("title"),
            "year": p.get("year"),
            "authors": p.get("authors"),
            "summary": (p.get("summary") or "")[:400]
        })
    
    prompt = f"""You are a PhD Academic Advisor.
Organize the following papers on the topic: "{topic}" into a 4-stage PhD literature reading roadmap.

Curated Papers:
{json.dumps(papers_info, indent=2)}

Return ONLY a single valid JSON object with this exact structure:
{{
  "topic": "{topic}",
  "executive_summary": "Two sentences explaining how to master this topic progressively.",
  "stages": [
    {{
      "stage_number": 1,
      "stage_name": "Stage 1: Foundations & Prerequisites",
      "stage_goal": "Understand seminal foundations",
      "papers": [
        {{
          "title": "Exact paper title",
          "year": "Year",
          "why_read": "Why read this first",
          "key_takeaway": "Main breakthrough"
        }}
      ]
    }},
    {{
      "stage_number": 2,
      "stage_name": "Stage 2: Core Architectures & Baselines",
      "stage_goal": "Master standard architectures",
      "papers": [ ... ]
    }},
    {{
      "stage_number": 3,
      "stage_name": "Stage 3: Recent SOTA & Optimization",
      "stage_goal": "Understand current state-of-the-art",
      "papers": [ ... ]
    }},
    {{
      "stage_number": 4,
      "stage_name": "Stage 4: Open Frontier & PhD Research Gaps",
      "stage_goal": "Synthesize unsolved problems for a thesis",
      "research_gaps": [
        {{
          "gap_title": "Title of open gap",
          "problem_statement": "Why existing literature fails here",
          "suggested_approach": "Proposed hypothesis or angle"
        }}
      ]
    }}
  ]
}}

CRITICAL: Output ONLY valid JSON. No markdown code blocks, no backticks, no unescaped newlines inside strings.
"""
    raw_response = generate(prompt)
    cleaned = raw_response.strip()
    if cleaned.startswith("```json"):
        cleaned = cleaned[7:]
    if cleaned.startswith("```"):
        cleaned = cleaned[3:]
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]
    cleaned = cleaned.strip()
    
    # Try direct parse with strict=False to tolerate literal control characters/newlines
    try:
        return json.loads(cleaned, strict=False)
    except Exception:
        pass

    # Extract JSON object with regex if extra text surrounds it
    match = re.search(r"\{[\s\S]*\}", cleaned)
    if match:
        try:
            return json.loads(match.group(0), strict=False)
        except Exception:
            pass

    # Fallback structure if the LLM output is malformed
    return {
        "topic": topic,
        "executive_summary": "Auto-generated PhD reading path across retrieved literature.",
        "stages": [
            {
                "stage_number": 1,
                "stage_name": "Stage 1: Foundations",
                "stage_goal": "Grasp foundational concepts",
                "papers": [{"title": p.get("title", ""), "year": p.get("year", ""), "why_read": "Core paper in field", "key_takeaway": (p.get("summary") or "")[:150]} for p in papers[:2]]
            },
            {
                "stage_number": 2,
                "stage_name": "Stage 2: Recent Advances",
                "stage_goal": "Examine modern approaches",
                "papers": [{"title": p.get("title", ""), "year": p.get("year", ""), "why_read": "Modern contribution", "key_takeaway": (p.get("summary") or "")[:150]} for p in papers[2:4]]
            }
        ]
    }
