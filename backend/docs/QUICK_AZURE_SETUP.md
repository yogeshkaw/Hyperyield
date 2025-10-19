# Quick Azure OpenAI Setup

## 1. Configure Environment

Edit `.env`:

```bash
# Set provider to azure
LLM_PROVIDER=azure

# Add Azure credentials
AZURE_OPENAI_API_KEY=your_azure_api_key_here
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT=gpt-4
```

## 2. Test Configuration

```bash
source venv/bin/activate
python docs/test_azure_integration.py
```

## 3. Use in Code

```python
from src.utils.llm_factory import get_llm

# Uses Azure (from .env)
llm = get_llm()
response = await llm.ainvoke("Analyze EGLD market")
```

## Switch Back to OpenAI

```bash
# In .env
LLM_PROVIDER=openai
```

## Documentation

- Full setup: [docs/AZURE_OPENAI_SETUP.md](docs/AZURE_OPENAI_SETUP.md)
- Examples: [examples/llm_provider_examples.py](examples/llm_provider_examples.py)
- Implementation: [../docs/AZURE_OPENAI_IMPLEMENTATION.md](../docs/AZURE_OPENAI_IMPLEMENTATION.md)
