# VibeScout: Model Card

## 1. Model Name

**VibeScout 2.0** retrieves catalog songs for a listener's natural-language
request and answers using those records as evidence.

## 2. Goal / Task

The assistant helps listeners discover songs by describing a mood, genre, or
sound. It retrieves relevant catalog records before answering. If configured
with an OpenAI API key, it uses retrieval-augmented generation (RAG); otherwise,
it produces an offline answer directly from the retrieved records.

## 3. Data Used

The catalog has 20 songs. It includes 17 genres and 16 mood labels. Each song has a title, artist, genre, mood, energy, tempo, valence, danceability, and acousticness. The example data is small and manually assembled. It has no real listening history, likes, skips, or playlist data.

## 4. Algorithm Summary

The assistant searches metadata and descriptors derived from song attributes,
then passes the best-matching records to the hosted model as context. The model
selects and orders only retrieved song IDs, which the app checks against the
retrieved set before composing an answer from canonical catalog facts. Offline
mode uses the same retrieved tracks without hosted generation. The separate
scoring experiment gives one point for genre, one for mood, and up to four for
energy similarity.

## 5. Observed Behavior / Biases

The catalog has only one rock song, so any rock-centered retrieval is limited by
that catalog gap, not proof that every rock fan prefers Storm Runner. Retrieval
uses lexical terms and simple attribute-derived descriptors, not embeddings or
listening history; paraphrases may be missed. Generated answers can still be
incorrect despite the source constraint. The small catalog also has no
diversity rule, so related songs can crowd a result list.

## 6. Evaluation Process

Tests check that requests retrieve matching catalog entries, that offline
answers cite the retrieved records, and that hosted generation receives only
retrieved catalog context. Provider calls are mocked to keep the checks
reproducible and credential-free. The existing recommender was also evaluated
with five fixed profiles and a weight-change experiment.

- **High-Energy Pop vs. Chill Lofi:** Their lists do not overlap. Pop favors Sunrise City and Gym Hero; lofi favors Library Rain and Midnight Coding.
- **High-Energy Pop vs. Deep Intense Rock:** Both target high energy, so Gym Hero, No Apologies, and Iron Tempest appear in both. Genre and mood put Sunrise City and Storm Runner at the top of their respective lists.
- **High-Energy Pop vs. Conflicting Rock/Chill:** They share Gym Hero, No Apologies, and Iron Tempest. Their top tracks differ because their genre and mood preferences differ.
- **High-Energy Pop vs. Unsupported Mood:** They share Gym Hero, No Apologies, and Iron Tempest. Both target high energy, while “sad” has no match in the catalog.
- **Chill Lofi vs. Deep Intense Rock:** Their lists do not overlap. Low energy and lofi favor Library Rain; high energy and rock favor Storm Runner.
- **Chill Lofi vs. Conflicting Rock/Chill:** Their lists do not overlap, despite both asking for chill. The conflict profile's high energy and rock preference outweigh its mood match.
- **Chill Lofi vs. Unsupported Mood:** Their lists do not overlap. Their genre and energy preferences point in opposite directions.
- **Deep Intense Rock vs. Conflicting Rock/Chill:** They have the same five songs, but in a different order. Both request rock and high energy; mood changes the order.
- **Deep Intense Rock vs. Unsupported Mood:** They also have the same five songs in a different order. The unsupported mood earns no points, while the rock and energy preferences still match.
- **Conflicting Rock/Chill vs. Unsupported Mood:** Their top five and order are identical. This surprised me: changing “chill” to “sad” did not change the list because the chill matches were too low-energy to reach the top five.

Gym Hero also ranks highly for High-Energy Pop. It is pop and has high energy, even though its mood is “intense,” not “happy.” That makes sense under the score, but a listener who cares more about mood may disagree.

## 7. Intended Use and Non-Intended Use

This is a classroom demo for exploring catalog-grounded AI and simple
content-based recommendations. It is not a production music service and should
not be treated as a reliable measure of a person's taste or a replacement for
listening to the songs.

## 8. Ideas for Improvement

- Add more songs, especially in underrepresented genres and moods.
- Let listeners set several moods or preferences, not just one energy target.
- Add a variety rule so the top results do not become too similar.

## 9. Responsible-AI Reflection

### Limitations and Biases

The catalog is small and manually assembled, with only one rock song and uneven
coverage of genres and moods. This means results reflect gaps in the catalog,
not the full range of music or listener preferences. Retrieval uses keyword
matching and simple descriptors derived from attributes, so it can miss
paraphrases or overvalue a shared word. For example, “slow classical music”
also retrieves slow songs from other genres. The model's ranking can still be
subjective even though displayed titles and metadata come from catalog records.

### Potential Misuse and Prevention

This is intended only for music discovery, but a user could try to manipulate
the hosted model's selection with instructions embedded in a request, or
unintentionally expose sensitive text to the external provider. The app limits
the model's task to selecting IDs from retrieved records, validates every
returned ID, and renders song details from the catalog rather than trusting
free-form model claims. Provider requests have a timeout; failures are reported
and fall back to offline results. The README warns users not to submit
sensitive information. The API key is read from an environment variable rather
than stored in source code. This classroom app has no authentication or
rate-limiting, so it should not be exposed as a public service without adding
those protections.

### What Surprised Me During Reliability Testing

All 11 automated tests passed, including a test that deliberately returned a
song ID outside the retrieved results and confirmed that the app rejects it.
This showed that a plausible-looking model response still needs a concrete
validation check. I was also surprised by lexical retrieval behavior: a
“slow classical music” request includes slow tracks outside classical, while
“upbeat pop” can rank an intense-mood pop song highly. These are understandable
from the matching terms, but they show that passing software tests does not
prove that a recommendation captures a person's intent. Tests mock the hosted
provider; live ranking quality has not been measured.

### Collaboration with AI

I accepted the suggestion to retrieve catalog records before asking the model
to make recommendations. Retrieval gives the model relevant evidence and makes
the output traceable to this app's data. I did not accept free-form model-written
recommendation descriptions as originally suggested. Instead, I changed the
design so the model selects and orders retrieved song IDs, the app validates
those IDs, and the final text is composed from canonical catalog fields. This
is a better fit for a small catalog and easier to check, though it still does
not guarantee the model's ordering is appropriate.

This collaboration taught me that AI development involves more than getting a
working answer: it also requires deciding what the model may control, testing
how it fails, and being clear about what has not been evaluated.
