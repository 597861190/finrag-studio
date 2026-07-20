"""Knowledge retrieval node."""

from __future__ import annotations

from app.agent.state import AgentState
from app.agent.tools.rag_search import rag_search_tool
from app.rag.pipeline import RAGPipeline


class RetrieverNode:
    """执行知识库检索与证据聚合."""

    def __init__(self, pipeline: RAGPipeline):
        self.pipeline = pipeline

    def __call__(self, state: AgentState) -> AgentState:
        question = state["question"]
        knowledge_base_id = state.get("knowledge_base_id", "default")
        result = rag_search_tool(
            pipeline=self.pipeline,
            question=question,
            knowledge_base_id=knowledge_base_id,
        )

        tool_calls = list(state.get("tool_calls", []))
        tool_calls.append(
            {
                "tool_name": "rag_search",
                "tool_input": {
                    "question": question,
                    "knowledge_base_id": knowledge_base_id,
                },
                "tool_output": {
                    "rewrites": result["retrieval"]["rewrites"],
                    "candidate_count": len(result["retrieval"]["chunks"]),
                    "context": result["context"],
                    "answer": result["answer"],
                    "citations": result["citations"],
                },
            }
        )

        steps = list(state.get("steps", []))
        steps.append(
            {
                "name": "Knowledge Retrieval",
                "detail": (
                    f"执行 Hybrid Retrieval 与重排，命中 {len(result['retrieval']['chunks'])} 个候选片段，"
                    f"生成 {len(result['citations'])} 条证据引用。"
                ),
                "status": "completed",
            }
        )

        return {
            "tool_calls": tool_calls,
            "steps": steps,
            "rag_result": result,
            "retrieved_context": str(result["context"]),
            "tool_cursor": int(state.get("tool_cursor", 0)) + 1,
        }
