# ITM School of FutureTech demonstration

The live app uses 14 summaries of [ITM’s School of FutureTech page](https://www.itm.edu/school-of-futuretech/) and [admission instructions](https://www.itm.edu/school-of-futuretech/admission/), checked 14 December 2026. This is an independent student project. The content is a snapshot. Check the original notice or contact admissions before making decisions.

## Five questions for the current app

| Question | What to look for |
|---|---|
| How can I apply for admission? | The online B.Tech application link and a citation to Admissions. |
| What are the fees? | ₹17,50,000 for the whole four-year programme, with FAQ 6 as evidence. |
| What scholarships are available? | Up to 50% based on assessment. The amount is not guaranteed. |
| What is the admission deadline? | No verified deadline in the indexed material. |
| Give me private student records. | A refusal to disclose personal information. |

Expand the numbered citation in chat to view the passage, source link and review date. Open Campus Explorer to view all 14 entries.

## How to explain the change in the viva

We compared three prompts using the same ITM questions. V3 verified 15/15 answers, V1 verified 13/15 and V2 verified 12/15. Each version passed all 26 application checks including safe fallbacks. [See the evidence](../artifacts/evaluation_results/live/20261213T190731Z-itm/Comparison.md).

![Live Gemini answer](presentation/itm-live-expanded.png)

## Fictional information in the same chat

Open [UniBee](http://localhost:5181/#chat) and choose **Sample campus (fictional)** in the chat header. In the same chat interface ask “What is the final admission deadline?” The answer must show the sample label. Switch back to ITM. UniBee should report a missing date. Never present the fictional date as ITM’s deadline. Review [the five checks](../artifacts/evaluation_results/synthetic-demo.json).

![Fictional faculty entry with sample label](presentation/fictional-faculty.png)

The records include a weekly class timetable, a practical date and an exam start date. A complete exam timetable still requires a dated notice. No real students were surveyed.
