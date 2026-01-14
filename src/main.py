#!/usr/bin/env python3
"""
Climate Advisory Board - Main Entry Point

Multi-model AI consensus tool for living climate dynamics.
Pre-loads models with orientation document, queries in parallel, synthesizes responses.

Usage:
    python src/main.py "Your climate query here"
    python src/main.py --config custom_config.yaml "Your query"
    python src/main.py --show-individual "Your query"
"""

import argparse
import asyncio
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional

import yaml

from providers import get_provider, get_api_key, BaseProvider
from synthesizer import synthesize_responses, format_final_output


# Default paths
DEFAULT_CONFIG = Path(__file__).parent.parent / "config.yaml"
DEFAULT_ORIENTATION = Path(__file__).parent.parent / "resources" / "orientation.md"


def load_config(config_path: Path) -> dict:
    """Load configuration from YAML file."""
    if not config_path.exists():
        print(f"Config file not found: {config_path}")
        print("Copy config.example.yaml to config.yaml and add your API keys.")
        sys.exit(1)
    
    with open(config_path) as f:
        return yaml.safe_load(f)


def load_orientation(orientation_path: Path) -> str:
    """Load the orientation document."""
    if not orientation_path.exists():
        print(f"Orientation document not found: {orientation_path}")
        sys.exit(1)
    
    with open(orientation_path) as f:
        return f.read()


def setup_providers(config: dict) -> List[BaseProvider]:
    """Initialize enabled providers from config."""
    providers = []
    
    for model_config in config.get("models", []):
        if not model_config.get("enabled", True):
            continue
        
        provider_name = model_config["provider"]
        model = model_config["model"]
        
        # Get API key from config or environment
        api_key = model_config.get("api_key") or get_api_key(provider_name)
        
        if not api_key:
            print(f"Warning: No API key for {provider_name}, skipping...")
            continue
        
        try:
            provider = get_provider(provider_name, api_key, model)
            providers.append(provider)
            print(f"✓ Loaded: {provider.name}")
        except Exception as e:
            print(f"✗ Failed to load {provider_name}/{model}: {e}")
    
    return providers


def setup_synthesizer(config: dict) -> Optional[BaseProvider]:
    """Initialize the synthesizer provider."""
    synth_config = config.get("synthesizer", {})
    provider_name = synth_config.get("provider", "anthropic")
    model = synth_config.get("model", "claude-sonnet-4-20250514")
    
    api_key = synth_config.get("api_key") or get_api_key(provider_name)
    
    if not api_key:
        print(f"Warning: No API key for synthesizer ({provider_name})")
        return None
    
    try:
        return get_provider(provider_name, api_key, model)
    except Exception as e:
        print(f"Failed to load synthesizer: {e}")
        return None


async def query_provider(
    provider: BaseProvider,
    system: str,
    user: str
) -> tuple[str, str]:
    """Query a single provider and return (name, response)."""
    try:
        response = await provider.query(system, user)
        return provider.name, response
    except Exception as e:
        return provider.name, f"[Error: {e}]"


async def query_all_providers(
    providers: List[BaseProvider],
    orientation: str,
    query: str
) -> Dict[str, str]:
    """Query all providers in parallel."""
    
    system_prompt = f"""You are a member of the Climate Advisory Board, a multi-model consensus system for climate guidance.

You have been provided with the following orientation document on Living Climate Dynamics. Use this as your foundational framework for responding to queries.

---

{orientation}

---

When responding:
1. Ground your response in the framework provided
2. Be specific and actionable
3. Reference relevant equations or principles where helpful
4. Acknowledge uncertainty where it exists
5. Focus on what actually works based on living systems dynamics"""

    # Query all providers in parallel
    tasks = [
        query_provider(provider, system_prompt, query)
        for provider in providers
    ]
    
    results = await asyncio.gather(*tasks)
    
    return dict(results)


async def main_async(
    query: str,
    config_path: Path,
    orientation_path: Path,
    show_individual: bool = False
) -> str:
    """Main async entry point."""
    
    print("\n" + "=" * 60)
    print("CLIMATE ADVISORY BOARD")
    print("=" * 60 + "\n")
    
    # Load configuration
    print("Loading configuration...")
    config = load_config(config_path)
    
    # Load orientation document
    print("Loading orientation document...")
    orientation = load_orientation(orientation_path)
    print(f"  → {len(orientation):,} characters loaded\n")
    
    # Setup providers
    print("Initializing providers...")
    providers = setup_providers(config)
    
    if not providers:
        print("\nNo providers available. Check your API keys.")
        sys.exit(1)
    
    print(f"\n{len(providers)} models ready.\n")
    
    # Setup synthesizer
    print("Initializing synthesizer...")
    synthesizer = setup_synthesizer(config)
    
    if not synthesizer:
        print("Warning: No synthesizer available. Will return raw responses only.")
    else:
        print(f"  → Synthesizer: {synthesizer.name}\n")
    
    # Query all providers
    print("Querying models...")
    print("-" * 40)
    
    responses = await query_all_providers(providers, orientation, query)
    
    print("-" * 40)
    print(f"Received {len(responses)} responses.\n")
    
    # Synthesize if synthesizer available
    if synthesizer:
        print("Synthesizing responses...")
        synthesis = await synthesize_responses(
            responses, query, synthesizer, orientation
        )
    else:
        synthesis = "[No synthesizer available - showing raw responses]"
        show_individual = True
    
    # Format output
    output = format_final_output(query, responses, synthesis, show_individual)
    
    return output


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Climate Advisory Board - Multi-model AI consensus for climate guidance"
    )
    parser.add_argument(
        "query",
        help="Your climate-related query"
    )
    parser.add_argument(
        "--config", "-c",
        type=Path,
        default=DEFAULT_CONFIG,
        help="Path to config file (default: config.yaml)"
    )
    parser.add_argument(
        "--orientation", "-o",
        type=Path,
        default=DEFAULT_ORIENTATION,
        help="Path to orientation document (default: resources/orientation.md)"
    )
    parser.add_argument(
        "--show-individual", "-i",
        action="store_true",
        help="Show individual model responses in addition to synthesis"
    )
    parser.add_argument(
        "--output", "-O",
        type=Path,
        help="Write output to file instead of stdout"
    )
    
    args = parser.parse_args()
    
    # Run async main
    output = asyncio.run(main_async(
        args.query,
        args.config,
        args.orientation,
        args.show_individual
    ))
    
    # Output results
    if args.output:
        with open(args.output, "w") as f:
            f.write(output)
        print(f"\nOutput written to: {args.output}")
    else:
        print(output)


if __name__ == "__main__":
    main()
