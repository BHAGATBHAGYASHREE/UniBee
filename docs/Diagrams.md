# UniBee architecture

## 1. System
```mermaid
flowchart LR
  Guest --> UI[React and TypeScript]
  Admin --> UI
  UI --> API[FastAPI]
  API --> Auth[Guest ownership and admin authentication]
  API --> Routing[Keras intent classifier]
  Routing --> Search[MiniLM retrieval]
  Search <--> Chroma[(Chroma)]
  Search --> Prompt[Evidence and history]
  Prompt --> Gemini
  Gemini --> Check[Citation validator]
  Search --> Local[Retrieval only]
  Local --> API
  Check --> API
  API <--> DB[(SQLite)]
  Training[Training and evaluation] --> Files[Checkpoints and JSON]
  Files --> API
```

## 2. Neural network
```mermaid
flowchart TD
 Q[Question] --> V[TextVectorization up to 5000 words and 40 positions]
 V --> E[Masked embedding]
 E --> A[Global average pooling]
 E --> B[LSTM 48]
 E --> C[BiLSTM 64 per direction]
 A --> D[Dropout]
 B --> D
 C --> D
 D --> R[Dense 64 ReLU] --> P[Softmax 12]
 P --> S[Select checkpoint by validation macro F1]
 S --> T[Held-out test]
```
The branches are independent experiments. Inference uses only the winner.

## 3. Retrieval and generation
```mermaid
flowchart TD
 Q[Validate and clean] --> G{Safe and clear?}
 G -->|No| Redirect[Protect or clarify]
 G -->|Yes| C[Predict intent and embed query]
 C --> H{Above confidence floor?}
 H -->|Yes| K[Category search]
 H -->|No| W[Global search]
 K --> W
 W --> F[Merge and check relevance]
 F --> E{Evidence?}
 E -->|No| M[Report missing information]
 E -->|Yes| Key{Key available?}
 Key -->|No| L[Labelled local excerpt]
 Key -->|Yes| P[Build prompt and call Gemini]
 P --> V{Valid source and sentence?}
 V -->|Yes| A[Cited answer]
 V -->|Invalid or error| L
 V -->|No quotes| M
```

## 4. User journey
```mermaid
flowchart TD
 Home --> Explorer
 Home --> Chat
 Explorer --> Chat
 Chat --> Ask[Choose topic or enter question]
 Ask --> Reply[Answer or clarification]
 Reply --> Sources[Inspect evidence and status]
 Reply --> Vote[Save or rate]
 Sources --> Ask
 Vote --> Ask
 Chat --> History
 History --> Delete[Delete conversation and dependent responses]
 History --> Ask
 Home --> Lab[Inspect model and classify question]
 Home --> Login --> Dashboard
```

## 5. Document workflow
```mermaid
flowchart LR
 A[Admin upload] --> V{Allowed type and size?}
 V -->|No| X[Reject]
 V -->|Yes| T[Extract and clean pages]
 T --> G{Public text checks}
 G -->|Fail| X
 G -->|Pass| D[Store document and metadata]
 FAQ[Manual FAQ] --> G
 D --> C[Overlapping chunks]
 C --> E[MiniLM vectors] --> I[Replace Chroma entries]
 I --> R[Ready in Explorer and chat]
 R --> Edit[Edit or re-index] --> G
 I -->|Failure| F[Failed status]
```

## 6. Database relationships
```mermaid
erDiagram
 USERS ||--o{ CONVERSATIONS : owns
 CONVERSATIONS ||--o{ MESSAGES : contains
 MESSAGES ||--o| INTENT_PREDICTIONS : records
 MESSAGES ||--o| FEEDBACK : receives
 DOCUMENTS ||--|| DOCUMENT_METADATA : describes
 DOCUMENTS ||--o| FAQS : represents
 MODEL_TRAINING_RUNS ||--o{ EVALUATION_RESULTS : measures
 ADMINS {
   int id PK
   string username
   string password_hash
   string token
   float expires
 }
 USERS {
   int id PK
   string token
 }
 MESSAGES {
   int id PK
   int conversation FK
   string question
   string answer
   json sources
   boolean saved
 }
 DOCUMENTS {
   int id PK
   string title
   string category
   json pages
   string status
   boolean sample
 }
```
Admin access is checked at the API boundary. Source snapshots remain embedded in message JSON.

## 7. Proposed deployment
```mermaid
flowchart LR
 Client[Browser] --> Proxy[HTTPS reverse proxy]
 Proxy --> Static[React dist]
 Proxy -->|API| Worker[Single Uvicorn process]
 Worker --> Mount[Persistent SQLite and Chroma volume]
 Worker --> Models[Local Keras and MiniLM]
 Worker -->|Optional HTTPS| Gemini
 Secrets[Environment secrets] --> Worker
 Offline[Offline training] --> Models
```
Development uses the local Vite proxy. The HTTPS proxy is a deployment recommendation.
