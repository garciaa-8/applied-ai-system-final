# VibeScout: Catalog-Grounded Music Assistant

## Original Project: Music Recommender Simulation (Modules 1–3)

The original project modeled songs and listener preferences, then ranked tracks
with a content-based score based on genre, mood, and energy similarity. It also
explained recommendation scores and provided tests for loading the song catalog
and checking recommendation behavior. VibeScout keeps that recommender as a
baseline and adds a natural-language assistant that searches the catalog before
recommending music.

## Title and Summary

VibeScout helps listeners find music by describing the sound or mood they want,
such as “chill acoustic music for studying.” It retrieves relevant songs from
the included catalog and can use retrieval-augmented generation (RAG) to select
and order the best matches. Without an API key, it still works in offline,
source-grounded mode. This makes the recommendations traceable to real catalog
entries instead of producing unsupported song titles.

## Architecture Overview

The [system diagram](diagrams/system_diagram.md) shows the request flowing from
the Streamlit interface to the assistant and catalog retriever. The retriever
matches request terms against song metadata and descriptors derived from song
attributes, then returns the best-matching records. With an API key, the model
selects and orders song IDs from those records; the app validates the IDs and
builds the final response from catalog facts. Without a key, the app directly
formats an answer from the retrieved records. Listeners can inspect the
retrieved evidence, and automated tests check retrieval and response guardrails.

Main files:

- `src/main.py` — Streamlit interface and application flow.
- `src/assistant.py` — catalog retrieval, optional hosted model selection, and
  grounded response formatting.
- `src/recommender.py` — original content-based recommender and CSV loader.
- `data/songs.csv` — example song catalog.
- `tests/` — recommendation and assistant tests.
- `diagrams/system_diagram.md` — Mermaid architecture diagram.

## Setup Instructions

1. Install Python 3.9 or newer.
2. From the repository root, create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   On Windows PowerShell, use:

   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

3. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Start the app from the repository root:

   ```bash
   python -m streamlit run src/main.py
   ```

5. Open the local URL printed by Streamlit, enter a music request, and choose
   how many recommendations to show.

The app runs without an API key using offline grounded answers. To enable hosted
AI selection, configure an OpenAI API key before starting the app:

```bash
export OPENAI_API_KEY="your-api-key"
# Optional; defaults to gpt-4o-mini
export OPENAI_MODEL="gpt-4o-mini"
python -m streamlit run src/main.py
```

In PowerShell, set the variables with
`$env:OPENAI_API_KEY="your-api-key"` and
`$env:OPENAI_MODEL="gpt-4o-mini"`. Hosted mode sends the listener request and
retrieved song metadata to the OpenAI API; do not enter sensitive personal
information. If generation fails or returns invalid song IDs, the app reports
the error and uses an offline answer from the same retrieved catalog results.

## Sample Interactions

These are actual offline-mode outputs produced from the included `data/songs.csv`
catalog with a result limit of three. Hosted mode uses the model to select and
order among the retrieved records; the app still displays canonical catalog
facts.

**Input:** `chill acoustic music for studying`

```text
Here are the closest matches in the catalog:
- Focus Flow by LoRoom: lofi, focused, energy 0.40 (matched: acoustic, calm, chill, focused, lofi, low, mellow).
- Library Rain by Paper Lanterns: lofi, chill, energy 0.35 (matched: acoustic, calm, chill, lofi, low, mellow).
- Coffee Shop Stories by Slow Stereo: jazz, relaxed, energy 0.37 (matched: acoustic, calm, chill, low, mellow).
```

**Input:** `upbeat pop`

```text
Here are the closest matches in the catalog:
- Gym Hero by Max Pulse: pop, intense, energy 0.93 (matched: energetic, energy, high, pop, upbeat).
- Rooftop Lights by Indigo Parade: indie pop, happy, energy 0.76 (matched: energetic, energy, high, pop, upbeat).
- Sunrise City by Neon Echo: pop, happy, energy 0.82 (matched: energetic, energy, high, pop, upbeat).
```

**Input:** `slow classical music`

```text
Here are the closest matches in the catalog:
- Glass Cathedral by Elian Voss: classical, contemplative, energy 0.18 (matched: classical, slow).
- Blue Window by Isaiah Reed: soul, melancholic, energy 0.44 (matched: slow).
- Coffee Shop Stories by Slow Stereo: jazz, relaxed, energy 0.37 (matched: slow).
```

## Design Decisions

- **Retrieve first:** Recommendations come from the supplied catalog, giving the
  optional model evidence to work from rather than asking it to invent songs.
- **Constrain model output:** The model returns IDs from retrieved records, which
  the app validates. The final recommendation details are rendered from the
  catalog, not free-form model claims.
- **Keep an offline path:** Users can try the complete app without an API key or
  network dependency; a configured provider is only used for hosted selection.
- **Use lightweight lexical retrieval:** The app has no vector database or
  embedding setup to install. This is straightforward to inspect and test, but
  it can miss paraphrases or nuanced requests.
- **Expose evidence and errors:** The interface shows the retrieved matches;
  provider failures are reported before the app falls back to offline mode.

## Testing Summary

Run the test suite with:

```bash
python -m pytest
```

**Latest run:** 11/11 automated tests passed (`python3 -m pytest -q`).
Seven assistant tests verify metadata retrieval, source-grounded offline
answers, retrieved context sent to hosted generation, no-match handling,
empty-request validation, provider timeout handling, and rejection of IDs not
in the retrieved results. Four recommender tests cover the existing scoring
and ranking behavior. The provider is mocked, so these checks require no API
credentials and make no real network calls. Python compilation and a local
Streamlit HTTP smoke test also passed.

**What worked:** Retrieved catalog results flowed into the offline answer, and
hosted-mode validation rejected an out-of-scope song ID. Provider failure is
reported and the interface falls back to the grounded offline answer.

**What did not work / remains unproven:** Tests do not measure live-model
ranking quality or guarantee every natural-language paraphrase retrieves the
right songs; no live API call is part of the test suite. Lexical matching can
return surprising results when a word appears in a title or a request uses
terms not represented in the catalog.

**What we learned:** Checking the source IDs and testing failure cases makes
the system more predictable than judging answers by appearance alone, but
human review is still needed to decide whether the retrieved songs fit the
listener's intent.

## Reflection

This project showed me that a useful AI feature can be more reliable when it
retrieves evidence first and limits what the model is allowed to decide. I also
learned to test not only a successful answer, but empty retrieval, invalid
model output, and provider failure. The system’s limits are visible in its
small catalog and simple text matching, so the results should be treated as
suggestions rather than an authoritative measure of musical taste.
