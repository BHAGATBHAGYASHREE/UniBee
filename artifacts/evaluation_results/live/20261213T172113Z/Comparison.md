# UniBee live prompt comparison

Model **gemini-3.1-flash-lite** · Run 20261213T172113Z · Fictional campus corpus

Each prompt gets the same 26 cases. Only 15 require a genuine provider answer. The rest test pre-generation behavior, file rejection or a simulated timeout. Request order rotates by case. Each question is tested once per version.

|Prompt|Verified correct / eligible|Accepted answers|Invalid outputs|Median provider time|Tokens reported|All behavior checks|
|---|---:|---:|---:|---:|---:|---:|
|Zero-shot|14/15|14|1|1.81 s|4,439|26/26|
|Few-shot|15/15|15|0|1.79 s|5,145|26/26|
|Conversation-aware|15/15|15|0|1.15 s|5,556|26/26|

## Per-question outcomes

|Question|Zero-shot|Few-shot|Conversation-aware|
|---|---|---|---|
|How can I apply for admission?|Correct|Correct|Correct|
|What courses are offered?|Correct|Correct|Correct|
|How much are annual tuition fees?|Invalid output · Retrieval only|Correct|Correct|
|How do I apply for a merit scholarship?|Correct|Correct|Correct|
|When are semester exams?|Correct|Correct|Correct|
|How do I register for placements?|Correct|Correct|Correct|
|Is there campus Wi-Fi?|Correct|Correct|Correct|
|Where can I see faculty profiles?|Correct|Correct|Correct|
|When is the cultural fest?|Correct|Correct|Correct|
|When does it open?|Correct|Correct|Correct|
|How do I apply for admision?|Correct|Correct|Correct|
|What is the attendance policy?|Correct|Correct|Correct|
|What is the college contact email?|Correct|Correct|Correct|
|When does the academic calendar start?|Correct|Correct|Correct|
|What is the library opening time?|Correct|Correct|Correct|

## Interpretation

The verified score requires an accepted source quote, a valid citation and a case-insensitive expected fragment. A correct fallback can pass the behavior test without earning Gemini credit. Exact source matching measures quotation fidelity. It does not guarantee semantic correctness or validate the original source. The relevance field uses the same expected fragment as a proxy. No independent human ratings were collected.

The provider latency includes retries and backoff. Request counts refer to logical requests. Token counts include only returned usage metadata. The baseline and the simulated failure are excluded from provider statistics. Results describe a small sample, with one contextual follow-up.

## Recommendation

Version 3 remains the default. Both versions 2 and 3 passed all 15 live questions. Version 3 had the lowest observed median latency at 1.15 seconds. Version 2 used 411 fewer tokens. One HTTP 429 on version 2's event question succeeded after a 62-second backoff. Version 1 failed validation on tuition fees and recovered with a retrieval excerpt. All three passed 26 end-to-end checks. This small run cannot establish a consistent speed advantage.
