# Azure OpenAI Setup Guide

This guide explains how to configure and use Azure OpenAI with HyperYield.

## Overview

HyperYield supports multiple LLM providers:
- **OpenAI** (default) - Direct OpenAI API
- **Azure OpenAI** - OpenAI models through Azure
- **Anthropic** - Claude models

## Azure OpenAI Configuration

### Step 1: Create Azure OpenAI Resource

1. Log in to [Azure Portal](https://portal.azure.com)
2. Create a new Azure OpenAI resource
3. Note your:
   - **Endpoint** (e.g., `https://your-resource.openai.azure.com/`)
   - **API Key** (found in Keys and Endpoint section)
   - **Deployment Name** (e.g., `gpt-4`, `gpt-35-turbo`)

### Step 2: Deploy a Model

1. In your Azure OpenAI resource, go to "Model deployments"
2. Create a new deployment:
   - Select model (e.g., GPT-4, GPT-3.5 Turbo)
   - Give it a deployment name (e.g., `gpt-4`)
   - Configure capacity (tokens per minute)

### Step 3: Configure HyperYield

Update your `.env` file:

```bash
# Set provider to azure
LLM_PROVIDER=azure

# Azure OpenAI credentials
AZURE_OPENAI_API_KEY=your_azure_api_key_here
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT=gpt-4
AZURE_OPENAI_API_VERSION=2024-02-15-preview
```

### Step 4: Install Dependencies

```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

This will install `langchain-azure-openai==0.1.0`.

## Usage

### Using the LLM Factory

The LLM factory automatically selects the correct provider based on your configuration:

```python
from src.utils.llm_factory import get_llm

# Uses provider from settings (LLM_PROVIDER env variable)
llm = get_llm()

# Explicitly use Azure OpenAI
llm = get_llm(provider="azure")

# Use specific deployment/model
llm = get_llm(provider="azure", model="gpt-35-turbo")

# Adjust temperature
llm = get_llm(provider="azure", temperature=0.5)
```

### Example: Market Analysis with Azure OpenAI

```python
from src.utils.llm_factory import get_llm
from langchain.prompts import ChatPromptTemplate

# Create Azure OpenAI LLM
llm = get_llm(provider="azure", temperature=0.7)

# Create prompt
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a DeFi market analyst."),
    ("user", "Analyze the current EGLD/USDC market: {market_data}")
])

# Create chain
chain = prompt | llm

# Invoke
result = await chain.ainvoke({
    "market_data": "Price: $40.25, Volume: $2.5M, 24h Change: +5.2%"
})

print(result.content)
```

### Switching Providers

You can easily switch between providers by changing the `LLM_PROVIDER` environment variable:

**OpenAI:**
```bash
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
```

**Azure OpenAI:**
```bash
LLM_PROVIDER=azure
AZURE_OPENAI_API_KEY=...
AZURE_OPENAI_ENDPOINT=https://...
AZURE_OPENAI_DEPLOYMENT=gpt-4
```

**Anthropic (Claude):**
```bash
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-...
```

## Advanced Configuration

### Multiple Deployments

You can override the deployment at runtime:

```python
# Use GPT-3.5 Turbo for faster responses
fast_llm = get_llm(provider="azure", model="gpt-35-turbo")

# Use GPT-4 for complex analysis
advanced_llm = get_llm(provider="azure", model="gpt-4")
```

### Custom Parameters

Pass additional Azure-specific parameters:

```python
llm = get_llm(
    provider="azure",
    model="gpt-4",
    temperature=0.7,
    max_tokens=1000,
    top_p=0.95,
    frequency_penalty=0.0,
    presence_penalty=0.0
)
```

### Error Handling

The LLM factory validates configuration and provides clear error messages:

```python
try:
    llm = get_llm(provider="azure")
except ValueError as e:
    print(f"Configuration error: {e}")
    # Error: Azure OpenAI API key not configured. Set AZURE_OPENAI_API_KEY in environment.
```

## Integration with Agents

HyperYield agents can use the LLM factory for AI-powered decision making:

```python
from src.utils.llm_factory import get_llm

class MarketAnalysisAgent:
    def __init__(self):
        self.llm = get_llm()  # Uses configured provider

    async def analyze(self, state):
        # Use LLM for market analysis
        prompt = f"Analyze market: {state['market_data']}"
        result = await self.llm.ainvoke(prompt)
        return result
```

## API Versions

Azure OpenAI API versions:
- `2024-02-15-preview` (default, recommended)
- `2023-12-01-preview`
- `2023-05-15`

Specify in `.env`:
```bash
AZURE_OPENAI_API_VERSION=2024-02-15-preview
```

## Pricing Comparison

| Provider | Model | Input (1M tokens) | Output (1M tokens) |
|----------|-------|-------------------|-------------------|
| OpenAI | GPT-4 Turbo | $10.00 | $30.00 |
| Azure OpenAI | GPT-4 Turbo | $10.00 | $30.00 |
| OpenAI | GPT-3.5 Turbo | $0.50 | $1.50 |
| Azure OpenAI | GPT-3.5 Turbo | $0.50 | $1.50 |
| Anthropic | Claude 3.5 Sonnet | $3.00 | $15.00 |

*Prices as of 2024. Check official pricing for updates.*

Azure OpenAI may offer:
- Enterprise support
- SLA guarantees
- Regional compliance
- Private networking

## Troubleshooting

### "Azure OpenAI API key not configured"

Ensure `.env` contains:
```bash
AZURE_OPENAI_API_KEY=your_actual_key_here
```

### "Deployment not found"

Check deployment name matches:
```bash
AZURE_OPENAI_DEPLOYMENT=gpt-4  # Must match Azure deployment name exactly
```

### "Rate limit exceeded"

Azure OpenAI has deployment-specific rate limits. Check your:
- Tokens per minute (TPM) quota
- Requests per minute (RPM) quota

Increase capacity in Azure Portal or implement retry logic.

### "Invalid API version"

Use a supported API version:
```bash
AZURE_OPENAI_API_VERSION=2024-02-15-preview
```

## Best Practices

1. **Use environment variables** - Never hardcode credentials
2. **Set appropriate rate limits** - Configure TPM/RPM based on usage
3. **Monitor costs** - Track token usage with Azure monitoring
4. **Test locally first** - Validate configuration before deployment
5. **Use deployment names** - Keep them consistent across environments
6. **Implement retry logic** - Handle rate limits gracefully
7. **Cache responses** - Reduce API calls for repeated queries

## Security

- Store API keys in Azure Key Vault (production)
- Use managed identities when possible
- Rotate keys regularly
- Monitor API usage for anomalies
- Restrict network access with VNets

## Resources

- [Azure OpenAI Documentation](https://learn.microsoft.com/en-us/azure/ai-services/openai/)
- [LangChain Azure OpenAI](https://python.langchain.com/docs/integrations/chat/azure_chat_openai)
- [Azure OpenAI Pricing](https://azure.microsoft.com/en-us/pricing/details/cognitive-services/openai-service/)
- [Model Availability](https://learn.microsoft.com/en-us/azure/ai-services/openai/concepts/models)

## Support

For issues with Azure OpenAI integration:
1. Check configuration with `python -c "from src.utils.llm_factory import get_llm; get_llm('azure')"`
2. Review logs for error details
3. Verify Azure resource is active and accessible
4. Check Azure OpenAI service health status
