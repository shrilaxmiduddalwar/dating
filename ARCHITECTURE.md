# Architectural Breakdown: Big Data Compatibility Pipeline

The "Big Data Relationship Compatibility Analyzer" is a complete end-to-end data processing and web application. Here's how the different components fit together:

## 🔄 Data Life Cycle

1.  **Synthetic Generation**: `data_generator.py` simulates millions of user profiles with diverse traits (e.g., extroversion, adventurousness).
2.  **Vectorization**: The `spark_processor.py` converts trait lists into dense feature vectors using **PySpark MLlib**.
3.  **Similarity Join (LSH)**:
    - Instead of a naive $O(n^2)$ comparison, we use **Locality Sensitive Hashing (LSH)**.
    - Profiles are hashed into buckets such that similar users end up in the same bucket.
    - We then only compare users within the same bucket to find the Top 5 matches.
4.  **Database Storage**: Pre-calculated matches are stored in **MongoDB** for sub-millisecond retrieval by the backend.
5.  **Real-Time API**: The **FastAPI** backend calculates real-time Euclidean distance between two active users while displaying insights from the pre-processed MongoDB dataset.

## 🧱 Component Interaction

```mermaid
graph TD
    A[data_generator.py] -->|JSON| B[users.json]
    B --> C[spark_processor.py]
    subgraph Big Data Engine
    C -->|Vectorize| D[traits as Vectors]
    D -->|LSH Join| E[Pairwise Similarity]
    end
    E -->|Pre-calculated Matches| F[(MongoDB)]
    G[Frontend] <-->|REST API| H[FastAPI Backend]
    H <-->|Query Stats| F
```

## 🛠️ Tech Stack Justification

-   **Apache Spark**: Chosen for horizontal scalability. As the user base grows from thousands to millions, the LSH algorithm ensures search time remains efficient.
-   **MongoDB**: An ideal NoSQL store for profile matches, allowing flexible schema changes and fast lookups.
-   **FastAPI**: A high-performance Python framework that provides clear API documentation and fast response times.
-   **Vanilla JS/CSS**: Used to demonstrate that premium UI/UX can be achieved without the overhead of heavy frameworks like React, keeping the project lightweight.
