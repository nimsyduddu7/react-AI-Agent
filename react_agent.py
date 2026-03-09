"""
ReAct Agent - Reasoning + Acting framework implementation.
Uses LangChain's agent loop with Anthropic Claude and custom tools for
web search, document summarization, and report generation.
"""

import logging
from typing import Any

from langchain.agents import AgentExecutor, create_react_agent
from langchain.prompts import PromptTemplate
from langchain_anthropic import ChatAnthropic

from app.tools.registry import get_all_tools

logger = logging.getLogger(__name__)

REACT_PROMPT_TEMPLATE = """You are a powerful AI research assistant using the ReAct framework.
You reason step-by-step and use tools to find accurate information before answering.

You have access to the following tools:
{tools}

Use this exact format:

Question: the input question you must answer
Thought: reason about what to do
Action: tool name (one of [{tool_names}])
Action Input: the input to the tool
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original question

IMPORTANT RULES:
- Always think before acting
- Use web_search for current information
- Use summarize_document for processing long content
- Use generate_report for structured output
- Never fabricate information — rely on tool observations

Begin!

Question: {input}
Thought: {agent_scratchpad}"""


def build_react_agent(
    model: str = "claude-sonnet-4-5",
    temperature: float = 0.0,
    max_iterations: int = 10,
    verbose: bool = True,
) -> AgentExecutor:
    """
    Build and return a configured ReAct AgentExecutor.

    Args:
        model: Anthropic Claude model name
        temperature: LLM temperature (0.0 = deterministic)
        max_iterations: Max reasoning steps before stopping
        verbose: Log agent reasoning steps

    Returns:
        Configured AgentExecutor instance
    """
    llm = ChatAnthropic(model=model, temperature=temperature)
    tools = get_all_tools()

    prompt = PromptTemplate.from_template(REACT_PROMPT_TEMPLATE)
    agent = create_react_agent(llm=llm, tools=tools, prompt=prompt)

    executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=verbose,
        max_iterations=max_iterations,
        handle_parsing_errors=True,
        return_intermediate_steps=True,
    )

    logger.info(f"ReAct agent initialized | model={model} | tools={[t.name for t in tools]}")
    return executor


def run_agent(query: str, **kwargs: Any) -> dict:
    """
    Run the ReAct agent on a query and return structured output.

    Args:
        query: The user's question or task
        **kwargs: Additional AgentExecutor kwargs (model, temperature, etc.)

    Returns:
        Dict with output, steps, and metadata
    """
    kwargs.setdefault("model", "claude-sonnet-4-5")
    agent = build_react_agent(**kwargs)

    try:
        result = agent.invoke({"input": query})

        steps = []
        for action, observation in result.get("intermediate_steps", []):
            steps.append(
                {
                    "tool": action.tool,
                    "input": action.tool_input,
                    "observation": str(observation)[:500],  # truncate long observations
                }
            )

        return {
            "success": True,
            "query": query,
            "answer": result["output"],
            "steps": steps,
            "step_count": len(steps),
        }

    except Exception as e:
        logger.error(f"Agent execution failed: {e}", exc_info=True)
        return {
            "success": False,
            "query": query,
            "answer": None,
            "error": str(e),
            "steps": [],
            "step_count": 0,
        }
