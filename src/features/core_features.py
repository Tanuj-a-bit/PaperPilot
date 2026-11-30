"""On-the-fly academic reasoning features powered across OpenAlex, arXiv, and Gemini.
Zero database, zero vector storage, zero disk saving.
"""

from src.llm.gemini_client import generate
from src.apis.unified_search import search_academic_papers

def live_academic_qa(question: str, topic: str = "", source: str = "all") -> dict:
    """
    1. Calls OpenAlex & arXiv live on-the-fly for relevant papers matching the question/topic.
    2. Streams retrieved paper abstracts directly into Gemini's context window.
    3. Returns citation-grounded answer citing paper titles, DOIs, and venues.
    """
    search_term = topic if topic.strip() else question
    live_papers = search_academic_papers(search_term, source=source, max_results=6)
    
    if not live_papers:
        return {
            "answer": f"No papers found across academic sources for query '{search_term}'.",
            "papers": []
        }
        
    papers_context = ""
    for idx, p in enumerate(live_papers):
        papers_context += f"\n[Paper {idx+1}] {p['title']} ({p.get('year', 'Recent')})\n"
        papers_context += f"Source/Venue: {p.get('source', '')} - {p.get('venue', '')}\n"
        papers_context += f"Authors: {p.get('authors', '')}\n"
        papers_context += f"Abstract: {p.get('summary', '')}\n"
        
    prompt = f"""You are PaperPilot, an academic research assistant powered by OpenAlex, arXiv, and Gemini.
Answer the user's question using ONLY the live academic papers fetched below.

RULES:
1. Always cite exact paper titles, authors, and source venue for every factual statement: [Paper Title, Source/Venue].
2. If the papers don't provide sufficient evidence to answer completely, explicitly mention what is missing.
3. Distinguish between empirical benchmark results and theoretical claims.

Live Academic Papers (OpenAlex / arXiv / IEEE):
{papers_context}

User Question:
{question}
"""
    answer = generate(prompt)
    return {
        "answer": answer,
        "papers": live_papers
    }


def live_compare_papers(selected_papers: list[dict]) -> str:
    """Performs real-time comparative analysis directly from paper metadata."""
    if len(selected_papers) < 2:
        return "Please select at least 2 papers to compare."
        
    context = ""
    for idx, p in enumerate(selected_papers):
        context += f"\n--- PAPER {idx+1}: {p['title']} ({p.get('year', 'N/A')}) [{p.get('source', '')}] ---\n"
        context += f"Venue: {p.get('venue', 'Academic Publication')}\n"
        context += f"Authors: {p.get('authors', '')}\n"
        context += f"Abstract: {p.get('summary', '')}\n"
        
    prompt = f"""Compare the following research papers live across these dimensions:
1. Core Objective / Problem Addressed
2. Proposed Method & Architecture
3. Benchmark / Evaluation Focus
4. Key Findings & Contributions
5. Stated or Inherent Limitations

Format as a structured markdown comparative matrix, followed by key takeaways.
Never invent details not present in the papers. If not found, write "Not mentioned in abstract".

Papers:
{context}
"""
    return generate(prompt)


def live_research_gaps(topic: str, live_papers: list[dict]) -> str:
    """Discovers recurring limitations and PhD research gaps from live queries."""
    context = ""
    for idx, p in enumerate(live_papers):
        context += f"\n- {p['title']} ({p.get('year', '')}) [{p.get('source', '')}]:\n  {p.get('summary', '')}\n"
        
    prompt = f"""You are an elite PhD Academic Advisor.
Based on these live academic papers retrieved from OpenAlex & arXiv for "{topic}":
{context}

Analyze the cross-paper limitations and suggest 3 high-impact PhD Research Gaps:
For each gap:
1. **Gap Title**
2. **Current Failure Mode / Limitation in literature** (cite specific papers)
3. **Proposed Novel PhD Direction**
4. **Viable Methodology & Expected Contribution**
"""
    return generate(prompt)
