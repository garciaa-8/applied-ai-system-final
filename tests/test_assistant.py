import json
from io import BytesIO
from unittest.mock import patch

import pytest

from src.assistant import AssistantError, answer_query, retrieve_songs
from src.recommender import load_songs


@pytest.fixture
def songs():
    return load_songs("data/songs.csv")


def test_retrieval_uses_song_metadata_and_attribute_descriptors(songs):
    results = retrieve_songs("chill acoustic music for studying", songs, limit=5)

    assert results
    assert results[0][0]["title"] == "Focus Flow"
    assert "acoustic" in results[0][2]
    assert all(score > 0 for _, score, _ in results)


def test_offline_answer_is_built_from_retrieved_sources(songs):
    result = answer_query("Neon Echo happy", songs, limit=2)

    assert result.mode == "offline grounded"
    assert len(result.sources) == 2
    assert result.sources[0][0]["title"] == "Sunrise City"
    assert "Sunrise City" in result.answer
    assert "Neon Echo" in result.answer


def test_hosted_answer_receives_retrieved_catalog_context(songs):
    response_body = {
        "choices": [{
            "message": {
                "content": json.dumps({
                    "song_ids": [1],
                })
            }
        }]
    }
    with patch(
        "src.assistant.urlopen",
        return_value=BytesIO(json.dumps(response_body).encode("utf-8")),
    ) as mocked_urlopen:
        result = answer_query("Neon Echo happy", songs, api_key="test-key", limit=1)

    request = mocked_urlopen.call_args.args[0]
    payload = json.loads(request.data)
    assert result.mode == "retrieval-augmented generation"
    assert result.sources[0][0]["title"] == "Sunrise City"
    assert "Sunrise City" in result.answer
    assert "happy" in result.answer
    assert "Sunrise City" in payload["messages"][1]["content"]
    assert "Neon Echo" in payload["messages"][1]["content"]
    assert "test-key" not in payload["messages"][1]["content"]


def test_no_catalog_match_does_not_call_hosted_model(songs):
    with patch("src.assistant.urlopen") as mocked_urlopen:
        result = answer_query("unicorns in outer space", songs, api_key="test-key")

    assert not result.sources
    assert result.mode == "retrieval"
    mocked_urlopen.assert_not_called()


def test_retrieval_rejects_empty_requests(songs):
    with pytest.raises(ValueError, match="Describe the kind of music"):
        retrieve_songs("  ", songs)


def test_hosted_provider_failure_is_reported(songs):
    with patch("src.assistant.urlopen", side_effect=TimeoutError):
        with pytest.raises(AssistantError, match="Could not connect"):
            answer_query("happy pop", songs, api_key="test-key")


def test_hosted_answer_rejects_song_ids_outside_retrieval(songs):
    response_body = {
        "choices": [{
            "message": {
                "content": json.dumps({
                    "song_ids": [2],
                })
            }
        }]
    }
    with patch(
        "src.assistant.urlopen",
        return_value=BytesIO(json.dumps(response_body).encode("utf-8")),
    ):
        with pytest.raises(AssistantError, match="outside the retrieved catalog"):
            answer_query("happy pop", songs, api_key="test-key", limit=1)
