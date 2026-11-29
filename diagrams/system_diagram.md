# VibeScout System Diagram

```mermaid
flowchart TD
    H[Listener] -->|Natural-language request and result limit| UI[Streamlit app<br/>src/main.py]
    CSV[(Song catalog<br/>data/songs.csv)] -->|Load and cache| UI
    UI -->|Request and catalog| ORCH[Assistant flow<br/>src/assistant.py]
    ORCH -->|Tokenize and match metadata<br/>plus attribute descriptors| RET[Catalog retriever]
    CSV -->|Song metadata| RET
    RET -->|Top matching songs and evidence| CHECK{Any matching songs?}

    CHECK -->|No| EMPTY[Explain no matches<br/>suggest query terms]
    CHECK -->|Yes, no API key| OFFLINE[Offline grounded response<br/>canonical catalog facts]
    CHECK -->|Yes, API key configured| MODEL[Hosted model<br/>selects and orders retrieved song IDs]
    MODEL -->|Structured song IDs| VALIDATE{IDs belong to<br/>retrieved results?}
    VALIDATE -->|No or invalid response| ERROR[Report generation error]
    VALIDATE -->|Yes| GROUNDED[Build response from<br/>canonical catalog facts]
    ERROR -->|Visible error and fallback| OFFLINE

    EMPTY --> UI
    OFFLINE --> UI
    GROUNDED --> UI
    UI -->|Answer, mode, retrieved evidence| H
    H -.->|Review recommendations and evidence| UI

    subgraph Verification[Human and automated verification]
        TESTS[pytest suite<br/>tests/test_assistant.py]
        TESTS -->|Checks retrieval, offline answers,<br/>provider context and invalid IDs| ORCH
        REVIEW[Listener inspects<br/>recommendations and evidence]
    end
    UI --> REVIEW
    REVIEW --> H
```
