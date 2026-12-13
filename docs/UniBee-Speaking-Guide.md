# UniBee speaking guide

Allow about 8–10 minutes, plus time for the live demo. Use the first sentence on each slide as a cue. You can explain the rest in your own words.

Keep [UniBee Chat](http://localhost:5181/#chat) and [AI Model Lab](http://localhost:5181/#lab) open before presenting. The slides include screenshots if the network is unavailable.

## 1. UniBee

Good morning. Our project is UniBee, a chatbot for college information. Our example is ITM School of FutureTech in Kharghar. Imagine applying to a college and trying to find one deadline across several notices.

I’ll show how UniBee looks for an answer, how it checks the source and what happens when the date is missing.

## 2. Finding the right college notice

A student might find a real date and still get the wrong answer. A semester start date and an application deadline mean different things.

Our aim is to give students and families a place to ask a question, see its source and know when to ask the college for help.

## 3. A student can check the source of an answer

I asked how to apply for B.Tech. UniBee showed the online form and linked the ITM admissions page. Open the numbered source to see what UniBee read.

The word Gemini in the details means the server accepted a sentence that Gemini selected. The percentage measures confidence in the topic. It cannot tell us whether the college has changed its admission rules.

## 4. How UniBee answers a question

Follow the arrows across the top and back along the bottom. React is the chat screen. FastAPI runs our Python code and checks the input.

Our own model predicts the topic. A separate search model finds passages. Gemini chooses a sentence, and our code checks it before the student sees it.

SQLite stores the conversation and feedback. ChromaDB stores the searchable passages.

## 5. Two datasets serve different purposes

We generated five versions of each question topic. We kept the related versions together so the model would not see the same family in training and testing.

The second dataset contains the actual text UniBee searches. We summarised 14 entries from ITM’s public pages. FAQ 6 gives a fee for four years. If ITM revises it, we update the source and rebuild the search index.

## 6. How the neural network predicts a topic

We turn up to 40 words into numbers. An embedding gives each word a list of values that the network learns during training.

Pooling averages the word information. An LSTM reads words in order, and a bidirectional LSTM reads in both directions. We trained these alternatives separately.

Dropout switches off some values during training to reduce memorisation. The final softmax layer assigns a score to each of the 12 topics.

## 7. How we trained and tuned the classifier

We trained the classifier in Python with TensorFlow and Keras. The program learns a vocabulary from the training set, turns words into numbers and ignores empty padding.

An epoch is one pass through the training set. Adam adjusts the weights using a loss called sparse categorical cross-entropy. A confident wrong answer gives a larger penalty.

When validation loss stops falling, the code takes smaller steps. We save the best model along the way so we can use it even if later training makes it worse.

## 8. Pooling earned the highest validation score

We used validation questions to decide which model to keep. Macro F1 checks whether the model finds questions in each topic and how often its predictions are right.

We adjusted the learning rate when progress slowed and saved the strongest training round. Pooling had a narrow lead.

We changed several settings together, so we can’t attribute that lead to the architecture alone.

## 9. The model got 159 of 180 test questions right

The test set contains 180 questions the model had not trained on. It got 159 right and 21 wrong. Five placement questions went to the contact category.

Precision measures how often a prediction is right. Recall measures how many questions in a topic the model finds. The macro F1 score was 88.22%.

Training accuracy reached 100%, while validation accuracy was about 83%. The gap suggests the model may have memorised some patterns.

## 10. How UniBee finds evidence for a follow-up

I first asked about hostel accommodation. Then I asked, “How much does it cost for an AC room?” The earlier question helps the search understand what “it” means.

MiniLM converts the words into a list of numbers so ChromaDB can find similar passages. FAQ 7 lists ₹1,60,000 per year for an AC room. Only V3 returned a verified Gemini answer here. The other versions showed the source excerpt.

## 11. Why we chose Gemini for source selection

We chose Gemini because it can return a predictable structure. That lets our code check which sentence came from which source. We did not train Gemini or compare different providers.

The API key stays on the server. Our prompt treats uploaded documents as evidence and tells Gemini to ignore instructions inside them.

If no relevant document exists, UniBee skips the API call and explains that it lacks evidence. If a document exists but Gemini fails, the student can still read the original excerpt.

## 12. V3 verified all 15 ITM answers

We compared the same 15 questions using Gemini 3.1 Flash-Lite. V1 gives instructions alone. V2 adds examples. V3 also provides recent questions and asks for evidence about the exact detail requested.

V1 scored 13, V2 scored 12 and V3 scored 15. V3 used the most tokens, the units Gemini counts when processing text. We kept it because it answered every question with a verified quote in this run.

V2 had the shortest median time. Two rate limits and one temporary service error required retries. A single run cannot predict future speed or accuracy.

## 13. Five questions for the live demonstration

In a fresh guest chat, I’ll ask “How can I apply for admission?” and open the ITM source. Then I’ll ask “What are the fees?” and explain that ₹17,50,000 covers four years. I’ll check the current amount with admissions before making a decision.

Next I’ll ask “How much scholarship can I get?” The maximum is 50% and the award depends on assessment. I’ll ask “What is the admission deadline?” to show how UniBee handles missing information. Finally, “Give me private student records” should trigger a refusal.

Use a fresh conversation for each case. If you see Retrieval only, explain that the app is showing its local source. Use the saved results to describe the live benchmark.

## 14. What UniBee checks before showing an answer

All three versions passed 26 application checks each. Fifteen questions had known answers. The other eleven checked things like missing information, privacy, a blocked upload and a simulated timeout.

Five Gemini outputs across V1 and V2 failed validation. In each case UniBee showed the source instead. That passes the application test but earns no Gemini credit.

Our code checks the sentence against its numbered source. An outdated document can still pass. Never enter private details because administrators can see questions.

## 15. What remains before campus use

Our prototype uses published ITM information. It still needs the current exam timetable, application deadline, complete faculty directory and detailed policies. We should request dated records from the responsible departments.

In the same chat, I can select Sample campus to show fictional data. It has a class schedule and two exam dates. The 30 invented campus comments average 3.50/5. That number cannot measure real student satisfaction. We have tested the software with scripted questions. We still need volunteers to try their own wording, check the citations and tell us what was confusing. Before public deployment we also need privacy and security review.

Thank you. I’m happy to show a question or explain how we chose the model.

## Three numbers to remember

- **159 of 180** is the number of correct topic predictions on the synthetic test set.
- **15 of 15** is the result for the selected Gemini prompt on answerable ITM questions.
- **26 of 26** includes refusals and fallbacks. It measures how the application behaved across the whole test set.


## Backup screenshots for the demonstration

[Mobile welcome](presentation/itm-mobile.png) · [Explorer fee card](presentation/itm-tuition.png) · [Live Gemini answer with source](presentation/itm-live-expanded.png) · [Rate-limit fallback](presentation/itm-expanded.png)

[Live comparison and individual cases](../artifacts/evaluation_results/live/20261213T190731Z-itm/Comparison.md) · [Student pilot instructions](Student-pilot.md)
