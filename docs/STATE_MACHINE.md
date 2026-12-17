# LangGraph state machine

```mermaid
flowchart TD
 A([START]) --> B[Parse JD / user intent]
 B --> C[Extract must-have and nice-to-have]
 C --> D[Search resumes]
 D --> E[Rank candidates with evidence]
 E --> F[Generate explainable report]
 F --> G{Human feedback?}
 G -->|New criteria| C
 G -->|Accept / finish| H([END])
```
The app retains chat messages in Streamlit. A new criteria turn triggers a fresh ranking; the graph includes a human-feedback checkpoint.
