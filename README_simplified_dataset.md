# Simplified FLoRA IPS dataset

This prototype is designed for the paper **Decoding Gen-AI Assisted Information Problem Solving in Computer Science Education: A Fine-Grained Process Mining Approach**. It contains 120 synthetic, anonymized student cases and 2,982 event records patterned after the public FLoRA Open Data IPS description. The corrected generation rules enforce the intended ordering of high-, medium-, and low-performing groups for proposal score and core process intensity. It is intended to test data preparation, discovery, conformance, and performance-analysis code; it must not be reported as the original Figshare sample.

## Files

- `simplified_flora_ips_events.csv`: event log in process-mining format. One row is one event; `case_id` is the process instance and `activity_id` is the event identifier.
- `simplified_flora_ips_participants.csv`: case-level outcomes and aggregate process indicators.
- `generate_simplified_flora_dataset.py`: deterministic generator used to create the expanded prototype.

## Recommended experiment

Use `case_id` as the case identifier, `timestamp` as the event timestamp, and `activity` as the activity label. Compare process variants by `student_group` or `quality_band` and optionally stratify by `genai_used`. Calculate directly-follows graphs, variant frequencies, trace duration, activity counts, rework/revision rate, number of chatbot turns, and conformance against the reference path:

`open_task -> (highlight_source | write_prompt)* -> (receive_response | write_note)* -> draft_text -> (revise_text | write_prompt)* -> submit_proposal`

Useful derived measures are:

```text
trace_duration = max(timestamp) - min(timestamp)
chat_turn_ratio = chatbot_events / total_events
revision_rate = revision_events / max(writing_events, 1)
adaptation_rate = adaptation_events / max(chat_turns, 1)
```

For a real-data run, replace the prototype rows with the released records after applying participant-level joins, anonymisation, timestamp parsing, duplicate removal, and the study's stated inclusion criteria. Keep the synthetic prototype only for pipeline validation and examples.

## Minimal Python loading example

```python
import pandas as pd

events = pd.read_csv("simplified_flora_ips_events.csv", parse_dates=["timestamp"])
events = events.sort_values(["case_id", "timestamp"])
participants = pd.read_csv("simplified_flora_ips_participants.csv")

log = events[["case_id", "activity", "timestamp", "student_group", "quality_band"]]
```

## Interpretation

The activity labels operationalize four broad IPS stages: planning, information seeking, synthesis, and monitoring/adaptation. They are intentionally compact so that a process-mining implementation can be demonstrated without exposing dialogue text or personal information.
