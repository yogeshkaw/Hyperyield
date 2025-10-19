"""
LLM Provider Examples

Demonstrates how to use different LLM providers with HyperYield.
"""
import asyncio
from src.utils.llm_factory import get_llm
from langchain.prompts import ChatPromptTemplate


async def example_openai():
    """Example: Using OpenAI."""
    print("\n=== OpenAI Example ===")

    llm = get_llm(provider="openai", model="gpt-4-turbo-preview", temperature=0.7)

    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a DeFi trading assistant."),
        ("user", "Should I buy EGLD at ${price}?")
    ])

    chain = prompt | llm
    result = await chain.ainvoke({"price": "40.25"})

    print(f"Response: {result.content}")


async def example_azure_openai():
    """Example: Using Azure OpenAI."""
    print("\n=== Azure OpenAI Example ===")

    # Using default deployment from settings
    llm = get_llm(provider="azure", temperature=0.7)

    # Or specify deployment explicitly
    # llm = get_llm(provider="azure", model="gpt-4", temperature=0.7)

    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a DeFi market analyst specializing in MultiversX."),
        ("user", "Analyze this opportunity: {opportunity}")
    ])

    chain = prompt | llm
    result = await chain.ainvoke({
        "opportunity": "EGLD/USDC DCA at $40.25, market is bullish, volatility 0.34"
    })

    print(f"Response: {result.content}")


async def example_anthropic():
    """Example: Using Anthropic Claude."""
    print("\n=== Anthropic Claude Example ===")

    llm = get_llm(provider="anthropic", model="claude-3-5-sonnet-20241022", temperature=0.7)

    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a risk management specialist for DeFi trading."),
        ("user", "Evaluate risk for: {trade}")
    ])

    chain = prompt | llm
    result = await chain.ainvoke({
        "trade": "Buy 10 EGLD at $40.25, max position $500, 5% stop loss"
    })

    print(f"Response: {result.content}")


async def example_multi_provider():
    """Example: Using multiple providers in same workflow."""
    print("\n=== Multi-Provider Example ===")

    # Fast LLM for simple tasks (GPT-3.5 Turbo)
    fast_llm = get_llm(provider="azure", model="gpt-35-turbo", temperature=0.3)

    # Advanced LLM for complex analysis (GPT-4)
    advanced_llm = get_llm(provider="azure", model="gpt-4", temperature=0.7)

    # Use fast LLM for data extraction
    extraction_prompt = ChatPromptTemplate.from_messages([
        ("system", "Extract key metrics from market data."),
        ("user", "{data}")
    ])

    extraction_chain = extraction_prompt | fast_llm
    extracted = await extraction_chain.ainvoke({
        "data": "EGLD: $40.25, Vol: $2.5M, 24h: +5.2%, RSI: 62"
    })

    print(f"Extracted (GPT-3.5): {extracted.content}")

    # Use advanced LLM for strategic decision
    strategy_prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a senior DeFi strategist."),
        ("user", "Based on these metrics, recommend a trading strategy: {metrics}")
    ])

    strategy_chain = strategy_prompt | advanced_llm
    strategy = await strategy_chain.ainvoke({
        "metrics": extracted.content
    })

    print(f"Strategy (GPT-4): {strategy.content}")


async def example_streaming():
    """Example: Streaming responses from Azure OpenAI."""
    print("\n=== Streaming Example ===")

    llm = get_llm(provider="azure", temperature=0.7, streaming=True)

    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a DeFi educator."),
        ("user", "Explain DCA strategy in 3 sentences.")
    ])

    chain = prompt | llm

    print("Streaming response:")
    async for chunk in chain.astream({}):
        print(chunk.content, end="", flush=True)
    print("\n")


async def example_error_handling():
    """Example: Proper error handling."""
    print("\n=== Error Handling Example ===")

    try:
        # This will fail if Azure credentials not configured
        llm = get_llm(provider="azure")
        print("Azure OpenAI configured successfully!")

    except ValueError as e:
        print(f"Configuration error: {e}")
        print("Falling back to OpenAI...")

        try:
            llm = get_llm(provider="openai")
            print("OpenAI configured successfully!")
        except ValueError as e:
            print(f"OpenAI also failed: {e}")
            print("No LLM provider available!")


async def example_agent_integration():
    """Example: Using LLM factory in agent."""
    print("\n=== Agent Integration Example ===")

    class SimpleMarketAgent:
        def __init__(self):
            # Automatically uses configured provider
            self.llm = get_llm()

        async def analyze(self, market_data: dict):
            prompt = ChatPromptTemplate.from_messages([
                ("system", "You are a market analysis agent."),
                ("user", "Analyze: Price ${price}, Volume ${volume}, Change {change}%")
            ])

            chain = prompt | self.llm
            result = await chain.ainvoke(market_data)
            return result.content

    agent = SimpleMarketAgent()
    analysis = await agent.analyze({
        "price": "40.25",
        "volume": "2.5M",
        "change": "+5.2"
    })

    print(f"Agent Analysis: {analysis}")


async def main():
    """Run all examples."""
    print("HyperYield LLM Provider Examples")
    print("=" * 50)

    # Note: These examples require proper configuration in .env
    # Uncomment the examples you want to run

    # await example_openai()
    # await example_azure_openai()
    # await example_anthropic()
    # await example_multi_provider()
    # await example_streaming()
    await example_error_handling()
    # await example_agent_integration()

    print("\n" + "=" * 50)
    print("Examples complete!")


if __name__ == "__main__":
    asyncio.run(main())
