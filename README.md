# Climate Advisory Board

**Multi-Model AI Consensus Tool for Living Climate Dynamics**

A framework for querying multiple LLMs simultaneously about climate and land systems, pre-loaded with the Living Climate Dynamics orientation document. Returns synthesized guidance based on convergent responses.

## What This Is

Climate discourse is trapped in political framing, carbon tunnel vision, and false binaries. LLMs can process the actual physics of living systems without these filters.

This tool:
1. Pre-loads multiple LLMs with a technical orientation document on living climate dynamics
2. Sends your query to all models simultaneously
3. Synthesizes their responses into coherent guidance
4. Surfaces convergence and divergence across models

The orientation document contains the mathematical framework for understanding land-climate systems as coupled, circular processes governed by water coherence.

## Quick Start

```bash
# Clone the repo
git clone https://github.com/your-org/climate-advisory-board
cd climate-advisory-board

# Install dependencies
pip install -r requirements.txt

# Copy and edit config
cp config.example.yaml config.yaml
# Add your API keys to config.yaml

# Run a query
python src/main.py "How should we restore watershed function in a degraded semi-arid landscape?"
```

## Configuration

Edit `config.yaml` to specify:
- Which models to query
- API keys for each provider
- Synthesis model preference
- Response parameters

```yaml
models:
  - provider: anthropic
    model: claude-sonnet-4-20250514
    enabled: true
  - provider: openai
    model: gpt-4o
    enabled: true
  - provider: google
    model: gemini-2.0-flash
    enabled: true
  - provider: deepseek
    model: deepseek-chat
    enabled: true
  - provider: xai
    model: grok-2
    enabled: true

synthesizer:
  provider: anthropic
  model: claude-sonnet-4-20250514

parameters:
  max_tokens: 4096
  temperature: 0.7
```

## Supported Providers

| Provider | Models | API Key Env Var |
|----------|--------|-----------------|
| Anthropic | Claude 3.5/4 family | `ANTHROPIC_API_KEY` |
| OpenAI | GPT-4o, o1 | `OPENAI_API_KEY` |
| Google | Gemini 2.0 | `GOOGLE_API_KEY` |
| DeepSeek | DeepSeek-V3 | `DEEPSEEK_API_KEY` |
| xAI | Grok-2 | `XAI_API_KEY` |

Add more providers by extending `src/providers.py`.

## How It Works

### 1. Orientation Loading

Every model receives the `LLM_ORIENTATION_LIVING_CLIMATE.md` document as system context. This contains:

- Complete mathematical framework (E-C dialectic, water coherence tensor, threshold conditions)
- Epistemic orientation (how to engage without political capture)
- Implementation guidance (intervention hierarchy, scale-appropriate actions)
- Key equations and metrics

### 2. Parallel Querying

Your query goes to all enabled models simultaneously. Each model responds independently, grounded in the shared orientation.

### 3. Synthesis

The synthesizer model receives all responses and produces:

- **Convergence summary**: Where models agree
- **Divergence notes**: Where models differ and why
- **Integrated guidance**: Synthesized actionable recommendations
- **Confidence assessment**: Based on convergence strength

## Example Queries

```bash
# Watershed restoration
python src/main.py "What are the highest-leverage interventions for restoring water cycling in a degraded agricultural landscape?"

# Policy guidance
python src/main.py "How should regional water policy be structured to support living climate dynamics rather than just allocating water quantity?"

# Measurement
python src/main.py "What field measurements would indicate whether a landscape is above or below the coherence threshold?"

# Specific intervention
python src/main.py "Evaluate keyline design as a restoration intervention through the lens of water coherence and impedance removal."
```

## The Orientation Document

The core of this tool is the orientation document (`resources/orientation.md`). Key concepts:

**Circular Causation**: Land health and climate stability create each other through water coherence. Neither is "first cause."

**Water Coherence Tensor**: Water organization matters more than quantity. The tensor W_μν captures helicity alignment, liquid crystalline order, and topological memory.

**Threshold Dynamics**: Systems below η ≈ 0.62 fight entropy; above threshold, they self-maintain.

**Intervention Hierarchy**: 
1. Water coherence (highest leverage)
2. Soil interface
3. Biodiversity
4. Impedance removal

See `resources/orientation.md` for the complete framework.

## Extending the Tool

### Adding Providers

```python
# In src/providers.py

class NewProvider(BaseProvider):
    def __init__(self, api_key: str, model: str):
        self.client = NewProviderClient(api_key)
        self.model = model
    
    async def query(self, system: str, user: str) -> str:
        response = await self.client.chat(
            model=self.model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user}
            ]
        )
        return response.content
```

### Custom Synthesis Logic

The default synthesizer looks for convergence across responses. Modify `src/synthesizer.py` to implement alternative synthesis strategies.

### Domain Adaptation

Fork the orientation document for specific domains:
- Agricultural restoration
- Urban watershed management
- Coastal systems
- Grassland/savanna dynamics

## Background

This tool emerged from the Centropy Research Program's work on living climate dynamics. The orientation document represents ~1M tokens of synthesis across 9 independent derivation runs, converging on a mathematical framework that:

- Derives from first principles (Theory of Life)
- Converges across independent synthesis paths
- Anchors empirically to Navier-Stokes computational validation (η_attractor = 0.621 ± 0.009)
- Provides actionable implementation guidance

## License

MIT License — Use freely, extend openly, attribute kindly.

## Contributing

PRs welcome for:
- Additional provider integrations
- Improved synthesis algorithms
- Domain-specific orientation documents
- Translation to other languages
- Web interface / API server implementation

## Citation

If using this tool in research:

```
Climate Advisory Board: Multi-Model Consensus Tool for Living Climate Dynamics
Centropy Research Program, 2026
Based on: Synthropic Climate Synthesis (ToL-1 derivation)
```

---

*"The mathematics is clear. The path is visible. The work is possible."*
