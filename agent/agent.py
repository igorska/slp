"""LangChain agent setup with latest patterns."""
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from agent.tools import TOOLS
from agent.memory import memory_manager
from agent.prompts import SYSTEM_PROMPT
from config.settings import settings
from typing import Any


def create_defect_agent():
    """Create the vehicle defect analysis agent."""
    # Initialize LLM
    llm = ChatOpenAI(
        model="gpt-4o",
        temperature=0,
        api_key=settings.openai_api_key,
    )
    
    # Use tools from tools module
    tools = TOOLS
    
    # Create agent with memory
    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
        checkpointer=memory_manager.get_checkpointer(),
    )
    
    return agent


def invoke_agent(
    query: str,
    conversation_id: str | None = None
) -> dict[str, Any]:
    """
    Invoke the agent with a query.
    
    Args:
        query: User query
        conversation_id: Optional conversation ID for maintaining context
    
    Returns:
        Agent response with messages and conversation_id
    """
    agent = create_defect_agent()
    config = memory_manager.get_config(conversation_id)
    
    # Invoke agent
    response = agent.invoke(
        {"messages": [HumanMessage(content=query)]},
        config=config,
    )
    
    # Extract conversation_id from config
    conv_id = memory_manager.get_conversation_id(config)
    
    # Get the last message (agent's response)
    last_message = response["messages"][-1]
    
    return {
        "response": last_message.content if hasattr(last_message, "content") else str(last_message),
        "conversation_id": conv_id,
        "messages": [
            {
                "role": msg.__class__.__name__.replace("Message", "").lower(),
                "content": msg.content if hasattr(msg, "content") else str(msg),
            }
            for msg in response["messages"]
        ],
    }


def stream_agent(
    query: str,
    conversation_id: str | None = None
):
    """
    Stream agent responses.
    
    Args:
        query: User query
        conversation_id: Optional conversation ID
    
    Yields:
        Stream chunks from agent
    """
    agent = create_defect_agent()
    config = memory_manager.get_config(conversation_id)
    
    # Stream agent responses
    # LangGraph's stream() returns state updates
    for chunk in agent.stream(
        {"messages": [HumanMessage(content=query)]},
        config=config,
    ):
        yield chunk
