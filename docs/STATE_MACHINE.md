# LangGraph state machine

```mermaid
flowchart TD
    A([START]) --> B[Parse JD / user intent]
    B --> C[Extract must-have and nice-to-have]
    C --> D[Search resume repository]
    D --> E[Rank candidates with evidence]
    E --> F[Generate explainable report]
    F --> G{Human feedback?}
    G -->|New criteria| C
    G -->|Accept / finish| H([END])
```

The application exposes the feedback point as an interactive next turn. Each request rebuilds a ranking using the revised criteria; the UI retains conversation messages and displays the updated ranking.
