"""Evaluation module tests."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import create_app


def test_evaluation_datasets_expose_testset_fields():
    client = TestClient(create_app())

    response = client.get("/api/evaluation/datasets")
    assert response.status_code == 200

    datasets = response.json()
    assert datasets
    first_case = datasets[0]["cases"][0]
    assert first_case["question"]
    assert first_case["answer"]
    assert isinstance(first_case["contexts"], list)
    assert first_case["ground_truth"]


def test_evaluation_dataset_management_and_case_append():
    client = TestClient(create_app())

    create_response = client.post(
        "/api/evaluation/datasets",
        json={
            "dataset_id": "credit-risk-bench",
            "name": "Credit Risk Bench",
            "description": "测试信贷问答集。",
        },
    )
    assert create_response.status_code == 200
    assert create_response.json()["dataset_id"] == "credit-risk-bench"

    case_response = client.post(
        "/api/evaluation/datasets/credit-risk-bench/cases",
        json={
            "case_id": "case-001",
            "question": "信用风险暴露增加的原因是什么",
            "answer": "主要来自行业景气下行和客户集中度上升。",
            "contexts": ["行业景气下行导致违约压力抬升。"],
            "ground_truth": "行业景气下行和客户集中度上升。",
            "category": "risk",
        },
    )
    assert case_response.status_code == 200
    dataset = case_response.json()
    assert dataset["cases"][0]["case_id"] == "case-001"
    assert dataset["cases"][0]["answer"]

    fetch_response = client.get("/api/evaluation/datasets/credit-risk-bench")
    assert fetch_response.status_code == 200
    assert fetch_response.json()["dataset_id"] == "credit-risk-bench"


def test_evaluation_run_saves_experiment_and_returns_ragas_metrics():
    client = TestClient(create_app())

    response = client.post(
        "/api/evaluation/run",
        json={
            "dataset_id": "financial-rag-core",
            "case_id": "catl-growth",
            "question": "宁德时代2024年盈利增长原因是什么",
            "expected_answer": "动力电池出货增加、储能业务放量和原材料成本回落",
            "knowledge_base_id": "default",
        },
    )
    assert response.status_code == 200

    body = response.json()
    assert body["answer"]
    assert body["experiment_id"]
    assert body["ragas_metrics"]["faithfulness"] >= 0
    assert body["ragas_metrics"]["answer_relevancy"] >= 0
    assert body["ragas_metrics"]["context_precision"] >= 0
    assert body["ragas_metrics"]["context_recall"] >= 0
    assert body["trace"]["retrieval_results"]["dense"]
    assert body["trace"]["generation"]["citations"]

    experiments_response = client.get("/api/evaluation/experiments", params={"dataset_id": "financial-rag-core"})
    assert experiments_response.status_code == 200
    experiments = experiments_response.json()
    assert any(item["experiment_id"] == body["experiment_id"] for item in experiments)
