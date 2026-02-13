# Copyright CNOE Contributors (https://cnoe.io)
# SPDX-License-Identifier: Apache-2.0

from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph
from langgraph.checkpoint.memory import InMemorySaver

from ioa_observe.sdk.decorators import graph

from agent_devops.agent import agent_devops
from agent_devops.state import AgentState


@graph(name="devops-workflow")
def build_graph() -> CompiledStateGraph:
    graph_builder = StateGraph(AgentState)
    graph_builder.add_node("agent_devops", agent_devops)

    graph_builder.add_edge(START, "agent_devops")
    graph_builder.add_edge("agent_devops", END)

    # Set memory checkpointer
    checkpointer = InMemorySaver()

    return graph_builder.compile(checkpointer=checkpointer)


graph = build_graph()
