# UniBee presentation outline

1. UniBee
2. Finding the right college notice
3. A student can check the source of an answer
4. How UniBee answers a question
5. Two datasets serve different purposes
6. How the neural network predicts a topic
7. How we trained and tuned the classifier
8. Pooling earned the highest validation score
9. The model got 159 of 180 test questions right
10. How UniBee finds evidence for a follow-up
11. Why we chose Gemini for source selection
12. V3 verified all 15 ITM answers
13. Five questions for the live demonstration
14. What UniBee checks before showing an answer
15. What remains before campus use

See [the speaking guide](UniBee-Speaking-Guide.md) for the words to use on each slide.

# Viva preparation

## Problem and data

1. **What problem does UniBee solve?** It brings public campus notices and FAQs into one searchable interface and shows the text supporting each answer.
2. **Who can use it?** Students, parents and applicants can browse or chat as guests. Administrators authenticate to update sources and review usage.
3. **Why separate topics from facts?** Intent labels describe a question. A current fee or exam date belongs in an editable source.
4. **What is the unit of training?** One synthetic English question paired with one of twelve labels. IDs, provenance and split are retained for auditing.
5. **How did you obtain 1,200 rows?** Twelve classes times twenty topic families times five styles. Each class has 100 examples.
6. **How did you limit leakage?** We assigned whole families to one split, checked uniqueness and fit vocabulary only on training inputs. Shared templates remain a limitation.
7. **Why reserve three splits?** Training updates parameters. Validation selects checkpoints and architectures. The held-out test estimates performance after selection.
8. **What is an out-of-domain case?** A request outside supported campus information, such as a recipe. A closed-set classifier can confidently assign it a campus label, so retrieval and safety checks still matter.

## Deep learning

9. **What does TextVectorization do?** It standardizes text and converts tokens to indices, padding or truncating each example to forty positions.
10. **Why does the embedding table have fewer than 5,000 rows?** Five thousand is a cap. The fitted vocabulary contained 363 indices including reserved entries.
11. **How many parameters are in the selected embedding?** The 363 indices each have 64 coordinates, giving 23,232 learned values.
12. **What does masking do?** It keeps padding from contributing to the pooled representation or recurrent state.
13. **How does an LSTM retain information?** Learned gates control how much memory to preserve, update and expose at each step.
14. **Why use a bidirectional LSTM?** The complete question is available before inference, so forward and reverse passes can use context on both sides of a token.
15. **Why did pooling win?** It achieved the highest validation macro F1. Short questions often have distinctive keywords. More runs would be needed to explain the small margin conclusively.
16. **What is dropout?** During training it randomly masks some activations to discourage over-reliance on particular features.
17. **Why sparse categorical cross-entropy?** The class labels are integers. This loss penalizes low predicted probability for the correct class without requiring stored one-hot labels.
18. **What does Adam optimize?** It adjusts parameter updates using running estimates of gradients and squared gradients to minimize the training loss.
19. **How do the callbacks interact?** A custom callback adds validation F1. Checkpointing saves improvements, learning-rate reduction responds to stalled validation loss, and early stopping ends an unproductive run.
20. **What evidence suggests overfitting?** Training accuracy reached 100% at the selected epoch while validation accuracy was about 82.8%.
21. **How is macro F1 calculated?** Compute the harmonic mean of precision and recall per class, then take the unweighted mean across classes.
22. **What does a confusion matrix show?** Entry i,j counts true class i predicted as class j. Five placement test examples were classified as contact information.
23. **Is confidence a probability of correctness?** The highest softmax score measures relative model preference. Calibration on representative data is needed before interpreting it as a reliable success probability.

## Retrieval and generation

24. **Why two embedding models?** Keras embeddings learn task-specific intent features. MiniLM embeds passages and questions into the same semantic search space.
25. **Why overlap chunks?** An evidence sentence may cross a window boundary. Overlap preserves some surrounding text at extra indexing cost.
26. **What does cosine similarity measure?** The angle-based alignment of two vectors. With normalized embeddings it equals their dot product.
27. **What happens below confidence 0.65?** The retriever skips the category preference and searches all indexed material. Weak evidence leads to a fallback.
28. **Why run global retrieval even for strong predictions?** The classifier may be overconfident. A small category bonus lets a much better passage elsewhere remain competitive.
29. **What is zero-shot versus few-shot prompting?** Version 1 gives a task and format without examples. Version 2 demonstrates supported and unsupported questions.
30. **Why provisionally use version 3?** It includes recent question context and requests evidence for the exact attribute. V3 verified 15/15 ITM answers, compared with 13 for V1 and 12 for V2. It used the most tokens.
31. **How do you handle prompt injection?** Known patterns are blocked, evidence is serialized as untrusted data, and candidate quotes must match identified passages. Novel attacks can evade these checks.
32. **Can a perfectly quoted answer still be wrong?** Yes. A semester start date can be quoted correctly and still be irrelevant to an admission deadline.
33. **How is recall@3 measured?** For each answerable benchmark query, count a hit when a top-three passage has the required category and expected fact. Average those hit indicators.
34. **What happens if Gemini is unavailable?** A missing key enables local retrieval. Timeout, rate limits or invalid outputs produce labelled source excerpts when evidence exists.
35. **How would you compare live prompts fairly?** Freeze the corpus, model settings and cases. Run all variants, record provider errors and coverage, then blind reviewers to the version when rating correctness and relevance.

## Engineering and responsibility

36. **What does SQLite store?** Guest and administrator state, conversations, answer pairs, feedback, predictions, source metadata, FAQ records and experiment snapshots.
37. **How do you protect guest history?** A high-entropy browser identifier is hashed on the server. Every read and mutation checks ownership. Possession of the identifier grants access, so it must stay private.
38. **How does feedback affect the model?** Votes contribute to analytics. They do not automatically retrain the model. Reviewed mistakes can inform future labels.
39. **What is still needed before campus deployment?** Official source review, privacy and security testing, live provider evaluation, real user validation, better document isolation and operational monitoring.
40. **What result would change your model choice?** Consistent gains on independent, representative validation sets across repeated seeds could justify a recurrent model despite higher inference cost.
