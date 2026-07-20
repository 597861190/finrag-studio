"""FastAPI app entry."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.agent import router as agent_router
from app.api.chat import router as chat_router
from app.api.dashboard import router as dashboard_router
from app.api.evaluation import router as evaluation_router
from app.api.health import router as health_router
from app.api.knowledge import router as knowledge_router
from app.api.playground import diagnostics_router, router as playground_router
from app.api.settings import router as settings_router
from app.agent.graph import ResearchAgent
from app.chat.memory import ConversationMemory
from app.chat.service import ConversationService
from app.config import get_settings
from app.evaluation.service import EvaluationService
from app.ingestion.chunker import DocumentChunker
from app.ingestion.parser import DocumentParser
from app.knowledge.service import KnowledgeService
from app.rag.context.service import ContextBuilder
from app.rag.embedding.service import EmbeddingService
from app.rag.generation.service import LLMService
from app.rag.pipeline import RAGPipeline
from app.rag.reranker.service import Reranker
from app.rag.retrieval.service import Retriever
from app.rag.vectorstore.service import VectorStore
from app.services.metrics import MetricsService
from app.sql.database import FinancialDatabase


def create_app() -> FastAPI:
    """创建应用."""

    settings = get_settings()
    app = FastAPI(title=settings.app_name)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.cors_origins),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    embedding_service = EmbeddingService.from_settings(settings)
    vector_store = VectorStore()
    parser = DocumentParser()
    chunker = DocumentChunker()
    knowledge_service = KnowledgeService(
        parser=parser,
        chunker=chunker,
        embedding_service=embedding_service,
        vector_store=vector_store,
    )
    retriever = Retriever(embedding_service=embedding_service, vector_store=vector_store)
    reranker = Reranker()
    context_builder = ContextBuilder(
        max_chunks=settings.context_max_chunks,
        max_chars=settings.context_max_chars,
    )
    llm_service = LLMService.from_settings(settings)
    evaluation_service = EvaluationService(store_path=settings.evaluation_store_path)
    metrics_service = MetricsService()
    if settings.enable_sample_kb:
        knowledge_service.bootstrap_sample_knowledge_base()
        metrics_service.record_activity(
            title="Knowledge base initialized",
            detail="Loaded the default financial research corpus and indexed baseline chunks.",
            status="completed",
        )
    financial_database = FinancialDatabase(db_path=(Path(__file__).resolve().parents[1] / "data" / "financial.db"))
    pipeline = RAGPipeline(
        retriever=retriever,
        reranker=reranker,
        context_builder=context_builder,
        llm_service=llm_service,
    )
    research_agent = ResearchAgent(pipeline=pipeline, database=financial_database, llm_service=llm_service)
    conversation_memory = ConversationMemory()
    conversation_service = ConversationService(memory=conversation_memory, pipeline=pipeline)

    app.state.services = {
        "settings": settings,
        "embedding_service": embedding_service,
        "vector_store": vector_store,
        "knowledge_service": knowledge_service,
        "pipeline": pipeline,
        "evaluation_service": evaluation_service,
        "metrics_service": metrics_service,
        "research_agent": research_agent,
        "financial_database": financial_database,
        "conversation_memory": conversation_memory,
        "conversation_service": conversation_service,
    }

    app.include_router(health_router)
    app.include_router(dashboard_router)
    app.include_router(knowledge_router)
    app.include_router(chat_router)
    app.include_router(agent_router)
    app.include_router(playground_router)
    app.include_router(diagnostics_router)
    app.include_router(evaluation_router)
    app.include_router(settings_router)
    return app


app = create_app()
