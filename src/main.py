"""Streamlit entry point for the VibeScout music recommendation assistant."""

import logging
import os
from pathlib import Path
from typing import Dict, List

import streamlit as st

from src.assistant import AssistantError, answer_query
from src.recommender import load_songs

logger = logging.getLogger(__name__)
CATALOG_PATH = Path(__file__).resolve().parents[1] / "data" / "songs.csv"


@st.cache_data
def _load_catalog(path: str) -> List[Dict]:
    return load_songs(path)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    st.set_page_config(page_title="VibeScout", page_icon="🎵")
    st.title("VibeScout music assistant")
    st.write(
        "Describe the music you want. VibeScout searches its song catalog first, "
        "then builds an answer from the matching records."
    )

    try:
        songs = _load_catalog(str(CATALOG_PATH))
    except (OSError, ValueError, KeyError) as exc:
        logger.exception("Could not load the song catalog.")
        st.error(f"Could not load the song catalog: {exc}")
        return

    st.caption(f"Searching {len(songs)} catalog tracks.")
    with st.form("music_request"):
        query = st.text_area(
            "What are you in the mood for?",
            placeholder="Try: chill acoustic music for studying",
        )
        limit = st.slider("Recommendations", min_value=1, max_value=10, value=5)
        submitted = st.form_submit_button("Find music")

    if not submitted:
        return
    if not query.strip():
        st.warning("Describe the kind of music you want.")
        return

    api_key = os.getenv("OPENAI_API_KEY", "")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    try:
        result = answer_query(query, songs, api_key=api_key, model=model, limit=limit)
    except AssistantError as exc:
        logger.warning("Using offline answer after hosted generation failed: %s", exc)
        st.error(f"AI generation failed: {exc}")
        st.info("Showing a source-grounded offline answer instead.")
        result = answer_query(query, songs, limit=limit)

    logger.info(
        "Completed music request with %d retrieved records in %s mode.",
        len(result.sources),
        result.mode,
    )
    st.subheader("Your recommendations")
    st.caption(f"Answer mode: {result.mode}")
    st.write(result.answer)

    if result.sources:
        with st.expander("Retrieved catalog evidence"):
            for rank, (song, score, matched_terms) in enumerate(result.sources, start=1):
                st.markdown(
                    f"**{rank}. {song['title']} — {song['artist']}**  \n"
                    f"{song['genre']} · {song['mood']} · energy {float(song['energy']):.2f}  \n"
                    f"Matched: {', '.join(matched_terms)} · retrieval score {score:.0%}"
                )


if __name__ == "__main__":
    main()
