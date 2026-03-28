"""LangGraph chat agent for CopilotKit (AG-UI protocol)."""

from typing import List

from copilotkit import CopilotKitState
from langchain.tools import tool
from langchain_core.messages import SystemMessage
from langchain_core.runnables import RunnableConfig
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph
from langgraph.prebuilt import ToolNode
from langgraph.types import Command
from typing_extensions import Literal


class AgentState(CopilotKitState):
    """Agent state inheriting from CopilotKitState.

    CopilotKitState provides the 'messages' and 'copilotkit' fields
    needed for frontend tool integration.
    """
    pass


def _should_route_to_tool_node(tool_calls, fe_tools):
    """Return True if all tool calls are backend tools (none are frontend)."""
    if not tool_calls:
        return False
    fe_tool_names = {
        t.get("name") for t in fe_tools
    }
    for tc in tool_calls:
        name = tc.get("name") if isinstance(tc, dict) else getattr(tc, "name", None)
        if name in fe_tool_names:
            return False
    return True


@tool
def get_weather(location: str):
    """Get the weather for a given location."""
    return f"The weather in {location} is 72 degrees and sunny."


tools = [get_weather]


async def chat_node(
    state: AgentState, config: RunnableConfig
) -> Command[Literal["tool_node", "__end__"]]:
    """ReAct-style chat node that can call tools."""
    model = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

    # Merge backend tools with frontend tools provided by CopilotKit
    fe_tools = state.get("copilotkit", {}).get("actions", [])
    model_with_tools = model.bind_tools([*fe_tools, *tools])

    # Build system prompt with frontend context
    context_parts = ["You are a helpful assistant. Answer questions concisely."]
    for ctx in state.get("copilotkit", {}).get("context", []):
        desc = ctx.get("description", "") if isinstance(ctx, dict) else ""
        value = ctx.get("value", "") if isinstance(ctx, dict) else str(ctx)
        context_parts.append(f"\n{desc}:\n{value}")

    system_message = SystemMessage(content="\n".join(context_parts))

    response = await model_with_tools.ainvoke(
        [system_message, *state["messages"]],
        config,
    )

    if response.tool_calls and _should_route_to_tool_node(response.tool_calls, fe_tools):
        return Command(goto="tool_node", update={"messages": response})

    return Command(goto="__end__", update={"messages": response})


# Build the graph
workflow = StateGraph(AgentState)
workflow.add_node("chat_node", chat_node)
workflow.add_node("tool_node", ToolNode(tools=tools))
workflow.add_edge("tool_node", "chat_node")
workflow.set_entry_point("chat_node")

memory = MemorySaver()
graph = workflow.compile(checkpointer=memory)
