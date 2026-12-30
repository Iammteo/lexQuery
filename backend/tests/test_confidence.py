import pytest

from app.services.answer_service import compute_confidence
from app.services.retrieval_service import RetrievedChunk


def make_chunk(score: float, reranked: bool) -> RetrievedChunk:
    return RetrievedChunk(
        chunk_index=0,
        text="passage",
        document_id="doc",
        filename="contract.pdf",
        page_number=1,
        workspace_id="ws",
        matter_number=None,
        score=score,
        vector_score=0.0,
        bm25_score=0.0,
        reranked=reranked,
    )


def test_no_chunks_is_insufficient():
    assert compute_confidence([]) == (0.0, "Insufficient")


@pytest.mark.parametrize(
    "score,label",
    [(0.95, "High"), (0.7, "High"), (0.5, "Medium"), (0.25, "Low"), (0.05, "Insufficient")],
)
def test_reranked_score_is_used_as_is(score, label):
    assert compute_confidence([make_chunk(score, True)]) == (score, label)


def test_weak_reranked_passages_are_not_high():
    """Regression: these used to be multiplied by 30 and shown as High."""
    chunks = [make_chunk(s, True) for s in (0.06, 0.04, 0.03)]
    assert compute_confidence(chunks)[1] == "Insufficient"


def test_one_strong_passage_is_enough():
    chunks = [make_chunk(s, True) for s in (0.96, 0.05, 0.02)]
    assert compute_confidence(chunks) == (0.96, "High")


def test_fusion_scores_never_reach_high():
    top_in_both_lists = 2 / 61
    score, label = compute_confidence([make_chunk(top_in_both_lists, False)])
    assert label == "Medium"
    assert score < 0.7


def test_weak_fusion_scores_stay_low():
    assert compute_confidence([make_chunk(1 / 120, False)])[1] == "Low"
