import random
from datetime import datetime, timedelta, timezone
import pandas as pd

random.seed(20261204)
n_students = 120
topics = ["healthcare", "finance", "education", "agriculture", "sports", "social_media", "transportation", "gaming"]
rows, cases = [], []
base = datetime(2024, 9, 2, 8, 0, tzinfo=timezone.utc)

for i in range(1, n_students + 1):
    case_id = f"S{i:03d}"
    r = random.random()
    group = "high" if r < 0.30 else ("low" if r < 0.60 else "medium")
    genai = 0 if r > 0.90 else 1
    if not genai:
        group, variant = "non_user", random.choice(["non_genai_linear", "non_genai_iterative"])
    elif group == "high":
        variant = random.choice(["strategic_iterative", "evaluative_iterative"])
    elif group == "low":
        variant = random.choice(["minimal_linear", "prompt_copy_draft"])
    else:
        variant = random.choice(["balanced_iterative", "linear_revision"])
    topic = random.choice(topics)
    start = base + timedelta(days=random.randint(0, 10), hours=random.randint(0, 9), minutes=random.randint(0, 59))
    t = [start]
    events = []
    def add(activity, tool, actor, phase, concept):
        events.append((case_id, group, topic, f"A{len(rows)+len(events)+1:06d}", t[0].isoformat().replace("+00:00", "Z"), activity, tool, actor, phase, genai, concept, group))
        t[0] += timedelta(seconds=random.randint(20, 900))
    add("open_task", "navigation", "student", "planning", "task_definition")
    if random.random() < ({"high": 0.90, "medium": 0.70, "low": 0.45, "non_user": 0.35}[group]): add("set_goal", "writing", "student", "planning", "goal_setting")
    for _ in range(random.randint(0, 3)):
        add("highlight_source", "annotation", "student", "information_seeking", "source_evaluation")
        if random.random() < 0.55: add("write_note", "notes", "student", "information_seeking", "knowledge_capture")
    turns = 0
    if genai:
        turns = {"high": random.randint(7, 12), "medium": random.randint(4, 7), "low": random.randint(1, 3)}[group]
        for j in range(turns):
            add("write_prompt", "chatbot", "student", "information_seeking", "query_refinement" if j else "query_formulation")
            add("receive_response", "chatbot", "genai", "information_seeking", "response_evaluation")
            if group == "high" and random.random() < 0.45: add("write_note", "notes", "student", "synthesis", "knowledge_integration")
    writing = {"high": random.randint(5, 8), "medium": random.randint(3, 5), "low": random.randint(1, 3), "non_user": random.randint(1, 2)}[group]
    for _ in range(writing): add("draft_text", "writing", "student", "synthesis", "proposal_construction")
    revisions = {"high": random.randint(3, 6), "medium": random.randint(1, 3), "low": random.randint(0, 1), "non_user": random.randint(0, 1)}[group]
    for _ in range(revisions): add("revise_text", "writing", "student", "monitoring", "self_evaluation")
    adaptations = 0
    if genai and group in ("high", "medium"):
        adaptations = random.randint(1, 3) if group == "high" else random.randint(0, 2)
        for _ in range(adaptations):
            add("write_prompt", "chatbot", "student", "adaptation", "query_refinement")
            add("receive_response", "chatbot", "genai", "adaptation", "response_evaluation")
    add("submit_proposal", "submission", "student", "completion", "finalisation")
    rows.extend(events)
    base_score = {"high": 11.2, "medium": 9.3, "low": 7.4, "non_user": 6.8}[group]
    score = max(4, min(15, round(base_score + revisions * 0.18 + random.gauss(0, 0.35), 2)))
    cases.append([case_id, group, genai, topic, score, sum(x[5] == "set_goal" for x in events), turns, sum(x[5] in ("highlight_source", "write_note") for x in events), writing, revisions, adaptations, variant])

events_df = pd.DataFrame(rows, columns=["case_id","student_group","topic","activity_id","timestamp","activity","tool","actor","phase","genai_used","concept","quality_band"])
cases_df = pd.DataFrame(cases, columns=["case_id","student_group","genai_used","topic","proposal_score","planning_events","chat_turns","annotation_events","writing_events","revision_events","adaptation_events","process_variant"])
events_df.to_csv("simplified_flora_ips_events.csv", index=False)
cases_df.to_csv("simplified_flora_ips_participants.csv", index=False)
print(f"Generated {len(cases_df)} cases and {len(events_df)} events")
