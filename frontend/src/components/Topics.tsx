import {
  GraduationCap,
  BookOpen,
  Wallet,
  ClipboardList,
  BriefcaseBusiness,
  Landmark,
  CalendarDays,
  Users,
  ArrowUpRight,
} from "lucide-react";
import { demo } from "../services/api";
export const topics = [
  "Admissions",
  "Courses",
  "Fees & Scholarships",
  "Examinations",
  "Placements",
  "Campus Facilities",
  "Events",
  "Faculty",
];
export const categories = [
  "Admission",
  "Courses",
  "Fees",
  "Scholarship",
  "Examination",
  "Placement",
  "Campus Facilities",
  "Faculty",
  "Events",
  "General Campus Queries",
  "College Policies",
  "Contact Information",
];
export const questions = [
  "How can I apply for admission?",
  "What courses are offered?",
  "What are the tuition fees and scholarships?",
  "When are semester exams?",
  "How do I register for placements?",
  "Does the campus have Wi-Fi?",
  "When is the cultural fest?",
  "Where can I find faculty profiles?",
];
export function Topics({
  choose,
  itm = false,
}: {
  choose: (q: string) => void;
  itm?: boolean;
}) {
  const labels = demo ? ["Admissions","Timetable","Fees","Examinations","Placements","Attendance","Events","Faculty"] : itm
    ? [
        "Admissions",
        "Courses",
        "Programme fees",
        "Scholarships",
        "Placements",
        "Campus Facilities",
        "Events",
        "Contact ITM",
      ]
    : topics;
  const prompts = demo ? [
    "What is the final admission deadline?",
    "What is the Monday class timetable CS-05?",
    "What is the annual tuition fee?",
    "When do end-semester examinations commence?",
    "When is placement training?",
    "What is the minimum attendance?",
    "When is the AI workshop?",
    "Who teaches Deep Learning?",
  ] : itm
    ? [
        "How can I apply for B.Tech admission?",
        "What B.Tech specializations are offered?",
        "What is the total B.Tech CSE programme fee?",
        "What scholarships are available?",
        "What placement support is available?",
        "Does the campus have Wi-Fi?",
        "What events and hackathons are held on campus?",
        "What is the admissions office email?",
      ]
    : questions;
  return (
    <div className="topics">
      {[
        GraduationCap,
        BookOpen,
        Wallet,
        ClipboardList,
        BriefcaseBusiness,
        Landmark,
        CalendarDays,
        Users,
      ].map((Icon, i) => (
        <button key={i} onClick={() => choose(prompts[i])}>
          <span
            style={{
              background: [
                "#ffecaa",
                "#dedfff",
                "#d0efde",
                "#ffded2",
                "#d9ebff",
                "#ffe5ae",
                "#f9dfed",
                "#d9eee9",
              ][i],
            }}
          >
            <Icon />
          </span>
          {labels[i]}
          <ArrowUpRight size={17} />
        </button>
      ))}
    </div>
  );
}
