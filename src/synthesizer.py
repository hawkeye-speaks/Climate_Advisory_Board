"""
Synthesizer module for integrating responses from multiple LLMs.
"""

from typing import Dict, List
from .providers import BaseProvider


SYNTHESIS_PROMPT = """You are the synthesizer for the Climate Advisory Board. You have received responses from multiple AI models, all of which were pre-loaded with the same Living Climate Dynamics orientation document.

Your task is to synthesize these responses into coherent guidance.

## Your Output Structure

### 1. CONVERGENCE
What do the models agree on? List the points of strong agreement. These represent high-confidence guidance.

### 2. DIVERGENCE  
Where do the models differ? Note any disagreements and briefly explain why they might differ (different emphasis, interpretation, scope).

### 3. INTEGRATED GUIDANCE
Synthesize the responses into clear, actionable guidance. Prioritize convergent points. Where there's divergence, note it and offer your synthesis.

### 4. CONFIDENCE ASSESSMENT
Rate overall confidence (High/Medium/Low) based on:
- Degree of convergence across models
- Alignment with the orientation framework
- Specificity and actionability of guidance

## Principles

- Convergence across independent models increases confidence
- The orientation document provides the ground truth framework
- Practical, actionable guidance is the goal
- Surface tensions honestly rather than papering over them

---

## MODEL RESPONSES

{responses}

---

## USER'S ORIGINAL QUERY

{query}

---

Now synthesize these responses into integrated guidance.
"""


async def synthesize_responses(
    responses: Dict[str, str],
    query: str,
    synthesizer: BaseProvider,
    orientation: str
) -> str:
    """
    Synthesize responses from multiple models into integrated guidance.
    
    Args:
        responses: Dict mapping model names to their responses
        query: The original user query
        synthesizer: The provider instance to use for synthesis
        orientation: The orientation document content
    
    Returns:
        Synthesized guidance string
    """
    # Format responses for synthesis
    formatted_responses = []
    for model_name, response in responses.items():
        formatted_responses.append(f"### {model_name}\n\n{response}\n")
    
    responses_text = "\n---\n\n".join(formatted_responses)
    
    # Build synthesis prompt
    synthesis_user_prompt = SYNTHESIS_PROMPT.format(
        responses=responses_text,
        query=query
    )
    
    # The synthesizer also gets the orientation as system context
    system_prompt = f"""You are the synthesis component of the Climate Advisory Board.

You have access to the same orientation document as the other models:

{orientation}

Your role is to integrate multiple model responses into coherent, actionable guidance based on convergence analysis."""

    # Query the synthesizer
    synthesis = await synthesizer.query(system_prompt, synthesis_user_prompt)
    
    return synthesis


def format_individual_responses(responses: Dict[str, str]) -> str:
    """Format individual responses for display."""
    output = []
    output.append("=" * 60)
    output.append("INDIVIDUAL MODEL RESPONSES")
    output.append("=" * 60)
    
    for model_name, response in responses.items():
        output.append(f"\n### {model_name}\n")
        output.append("-" * 40)
        output.append(response)
        output.append("")
    
    return "\n".join(output)


def format_final_output(
    query: str,
    responses: Dict[str, str],
    synthesis: str,
    show_individual: bool = False
) -> str:
    """Format the complete output for display."""
    output = []
    
    output.append("=" * 60)
    output.append("CLIMATE ADVISORY BOARD")
    output.append("=" * 60)
    output.append(f"\n## Query\n\n{query}\n")
    output.append(f"\n## Models Consulted\n\n{', '.join(responses.keys())}\n")
    
    if show_individual:
        output.append(format_individual_responses(responses))
    
    output.append("\n" + "=" * 60)
    output.append("SYNTHESIZED GUIDANCE")
    output.append("=" * 60)
    output.append(f"\n{synthesis}")
    
    return "\n".join(output)
