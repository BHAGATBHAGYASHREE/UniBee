"""One family per topic. Assign whole families before rendering variants."""

import random, re, pandas as pd

random.seed(42)
topics = """Admission|apply for admission|entry requirements|application form|admission documents|entrance test|application deadline|transfer admission|admission interview|eligibility for admission|admission counselling|online application|international admission|application status|admission rounds|admission waitlist|entrance scores|application corrections|admission quotas|application withdrawal|admission appeal
Courses|course list|degree options|course duration|academic programmes|course syllabus|elective subjects|part time courses|engineering degree|online courses|course credits|postgraduate programmes|course registration|undergraduate degree|course prerequisites|degree specializations|course availability|science programmes|course audit|degree accreditation|diploma programmes
Fees|fee structure|tuition costs|fee payment|hostel fees|tuition refund|exam fees|fee receipt|lab charges|fee instalments|late payment penalty|library fees|course fees|tuition increase|fee breakdown|transport charges|tuition deposit|fee deadline|admission fees|annual tuition|fee portal
Scholarship|merit scholarships|financial aid|scholarship eligibility|student grants|scholarship renewal|scholarship form|sports scholarships|need based aid|scholarship deadline|scholarship documents|scholarship amount|minority scholarships|scholarship results|scholarship interview|grant applications|financial aid office|scholarship selection|government scholarships|scholarship disbursement|financial aid requirements
Examination|semester exams|exam timetable|examination schedule|exam results|exam hall ticket|exam registration|exam seating|practical exams|exam rules|exam centre|exam revaluation|exam pattern|midterm examination|exam preparation|supplementary exams|exam grading|examination dates|final exams|exam admit card|exam backlog
Placement|campus placements|job offers|placement statistics|placement cell|recruiters|internships|placement training|placement eligibility|placement report|placement interviews|placement packages|job fair|placement registration|placement companies|internship duration|placement season|job opportunities|placement consent|placement drives|internship support
Campus Facilities|campus wifi|library hours|hostel rooms|campus gym|sports facilities|campus canteen|library membership|hostel availability|campus transport|lab facilities|campus parking|hostel food|campus clinic|library books|campus accessibility|campus facilities|hostel security|campus lockers|library computers|recreation facilities
Faculty|faculty list|professor qualifications|faculty profiles|teaching staff|faculty mentors|professor office hours|faculty research|visiting professors|faculty directory|faculty experience|faculty departments|assistant professors|faculty publications|faculty advisors|staff qualifications|faculty vacancies|professor appointments|science faculty|professor availability|faculty expertise
Events|campus events|annual fest|event registration|cultural festival|event calendar|sports day|event venues|tech fest|upcoming workshops|event tickets|freshers party|club events|fest dates|event volunteers|college festival|workshop registration|event schedule|student events|music fest|festival passes
College Policies|attendance policy|dress code|college rules|leave policy|anti ragging rules|disciplinary policy|privacy policy|hostel rules|refund policy|campus regulations|academic integrity policy|visitor rules|student conduct policy|college policies|library rules|safety regulations|appeal policy|late arrival rules|grievance policy|disciplinary rules
Contact Information|college contact|office phone number|college email|college address|contact details|admission office email|helpline number|department contact|reception phone|registrar email|office address|contact number|support email|college phone|contact directory|office email|helpdesk number|faculty contact|enquiry email|campus address
General Campus Queries|academic calendar|campus overview|college history|campus tour|semester start|college holidays|campus life|college timings|campus map|academic year|college ranking|campus location|college overview|campus size|academic breaks|college opening|campus directions|semester induction|college motto|campus orientation"""
styles = [
    ["{}?", "any news on {}", "what about {}", "{} info pls"],
    [
        "Could you explain {} to me?",
        "Where can I learn about {}?",
        "I would appreciate details regarding {}.",
        "Please share information on {}.",
    ],
    [
        "hey how does {} work",
        "can u tell me about {}",
        "need help with {} asap",
        "got details on {}?",
    ],
    [
        "As a new student, what should I know about {} before joining?",
        "My parents asked me to find out about {}. Can you help?",
        "Is there an official guide I can check for updates about {}?",
        "Who can explain {} to someone planning to study here?",
    ],
    ["tell me about {}", "how do i check {}", "looking for {}", "where do i find {}"],
]
rows = []
for line in topics.splitlines():
    label, *families = line.split("|")
    assert len(families) == 20
    for i, f in enumerate(families):
        for j, options in enumerate(styles):
            s = f
            if j == 4:
                k = random.randint(1, len(s.split()[0]) - 1)
                s = s[:k] + s[k + 1 :]
            q = random.choice(options).format(s)
            rows.append(
                [
                    len(rows) + 1,
                    q,
                    label,
                    ["train", "validation", "test"][int(i >= 14) + int(i >= 17)],
                    "synthetic",
                ]
            )
df = pd.DataFrame(rows, columns="question_id question intent split data_source".split())
assert df.question.is_unique
df.to_csv("ai/datasets/intents.csv", index=False)
