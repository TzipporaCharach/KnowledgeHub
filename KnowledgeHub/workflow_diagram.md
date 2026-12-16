
# KnowledgeHub – Workflow Diagram

```mermaid
flowchart TD
    A([Start]) --> B[Load Markdown Documents]
    B --> C{Documents Found?}

    C -->|No| D[Emit DOCUMENTS_MISSING]
    D --> Z([End])

    C -->|Yes| E[Split Documents into Chunks]
    E --> F[Create Local Demo Vectors]
    F --> G[Load Structured Knowledge]
    G --> H[User Enters a Question]

    H --> I{Question Empty?}
    I -->|Yes| J[Emit VALIDATION_FAILED]
    J --> H

    I -->|No| K[Router Selects Search Type]

    K --> L{Structured Question?}

    L -->|Yes| M[Search Decisions, Rules and Warnings]
    L -->|No| N[Search Document Chunks]

    M --> O[Prepare Answer]
    N --> O

    O --> P[Display Answer]
    P --> H
```
