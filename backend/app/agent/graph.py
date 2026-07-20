"""LangGraph research agent."""

from __future__ import annotations

from typing import Any

from langgraph.graph import END, START, StateGraph

from app.agent.nodes.analysis import FinancialAnalysisNode
from app.agent.nodes.answer import AnswerNode
from app.agent.nodes.planner import planner_node
from app.agent.nodes.retriever import RetrieverNode
from app.agent.nodes.sql_agent import SQLAgentNode
from app.agent.tools.interfaces import AnswerGenerationBackend, FinancialDatabaseBackend, RAGSearchBackend
from app.agent.state import AgentState


class ResearchAgent:
    """金融 Research Agent."""

    def __init__(
        self,
        pipeline: RAGSearchBackend,
        database: FinancialDatabaseBackend,
        llm_service: AnswerGenerationBackend,
    ):
        self.pipeline = pipeline
        self.database = database
        self.llm_service = llm_service
        self.graph = self._build_graph()

    def _build_graph(self):
        workflow = StateGraph(AgentState)
        workflow.add_node("planner", planner_node)
        workflow.add_node("rag_search", RetrieverNode(self.pipeline))
        workflow.add_node("company_query", SQLAgentNode(self.database))
        workflow.add_node("financial_analysis", FinancialAnalysisNode())
        workflow.add_node("answer_generator", AnswerNode(self.llm_service))

        workflow.add_edge(START, "planner")
        workflow.add_conditional_edges("planner", self._route_from_planner, self._route_map())
        workflow.add_conditional_edges("rag_search", self._route_after_tool, self._route_map())
        workflow.add_conditional_edges("company_query", self._route_after_tool, self._route_map())
        workflow.add_conditional_edges("financial_analysis", self._route_after_tool, self._route_map())
        workflow.add_edge("answer_generator", END)
        return workflow.compile()

    def invoke(self, question: str, knowledge_base_id: str = "default") -> dict[str, Any]:
        """执行 Agent."""

        state: AgentState = {
            "question": question,
            "knowledge_base_id": knowledge_base_id,
            "tool_calls": [],
            "steps": [],
            "retrieved_context": "",
            "citations": [],
            "answer": "",
        }
        return self.graph.invoke(state)

    @staticmethod
    def _route_from_planner(state: AgentState) -> str:
        return ResearchAgent._next_tool(state)

    @staticmethod
    def _route_after_tool(state: AgentState) -> str:
        return ResearchAgent._next_tool(state)

    @staticmethod
    def _next_tool(state: AgentState) -> str:
        selected_tools = list(state.get("selected_tools", []))
        cursor = int(state.get("tool_cursor", 0))
        if cursor >= len(selected_tools):
            return "answer_generator"
        return selected_tools[cursor]

    @staticmethod
    def _route_map() -> dict[str, str]:
        return {
            "rag_search": "rag_search",
            "company_query": "company_query",
            "financial_analysis": "financial_analysis",
            "answer_generator": "answer_generator",
        }
