# alcovia tools

fastapi service with 8 tools for the alcovia assistant. it loads the synthetic data from `data/`, cleans it, checks caller permission on every call and returns one response shape.

## run and test

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --port 8000
pytest -q
```

python 3.12. 135 tests pass. tests write to a temp action log (`ALCOVIA_ACTIONS_LOG`), so the repo file stays clean.

## api

| endpoint | what it does |
|---|---|
| `GET /health` | returns `{"status": "ok"}` |
| `GET /tools` | returns `{name, description, input_schema}` for all 8 tools |
| `POST /tools/{name}` | takes `{caller_id, role, args}` |
| `POST /reset` | reloads `data/*.json`, clears the log, resets ids and counters |

every response is http 200 with `{"ok": true, "data": ...}` or `{"ok": false, "error": {"code", "message"}}`. `code` is `forbidden`, `not_found`, `invalid_request` or `needs_clarification`. an unexpected exception returns `invalid_request` with no internals. `needs_clarification` is defined and never raised; input is either valid or malformed, not ambiguous.

## tools

| tool | args | returns |
|---|---|---|
| `list_students` | optional `name` | in-scope students, blank name means all |
| `get_roadmap` | `student_id` | goals and milestones, `not_found` when no roadmap |
| `list_sessions` | `student_id`, optional `status` | earliest first, `summary` null when absent |
| `get_progress` | `student_id`, optional `from` and `to` | inclusive dates, earliest first, empty list is valid |
| `search_faqs` | `query` | current public faqs, best match first |
| `reschedule_session` | `session_id`, `new_datetime` | updated session |
| `escalate_to_coach` | `student_id`, `reason`, optional `summary` | `task_id`, `student_id`, `coach_id`, `reason` |
| `log_feedback` | `student_id`, `text` | `feedback_id`, `student_id` |

`data/sample_calls.json` has 1 request and response per tool and all 8 match byte for byte.

## who can call what

1. teen: own record only.
2. parent: linked children only.
3. coach: assigned students only, paused included.
4. `escalate_to_coach`: parents and coaches only, teens get `forbidden`.

an unknown caller or student returns `not_found`. a known caller acting on an out-of-scope student returns `forbidden`. i kept that split to match the spec codes. `internal_note`, `mentor_id`, `logged_by` and internal faq text never leave the service.

## decisions

time: all "now" logic reads `data/meta.json` (`2026-12-21T10:00:00+05:30`) and never the system clock.

`upcoming` means `status == "scheduled"` and `start >= now`. `past` means `start < now`, so it includes a still-scheduled session that already passed. a cancelled future session is not `upcoming` but appears when `status` is omitted.

reschedule: the session must be `scheduled` and start at least 12 hours from now. `new_datetime` must be future iso with a timezone, `Z` accepted. the new slot must sit outside 30 december to 3 january ist inclusive and must not overlap another scheduled session for the student. at most 3 successful reschedules per student in the current calendar month, ist.

faqs: same question keeps the newest `updated_at`, so `F017` beats `F002` and `F018` beats `F003`. scoring is 3 per question hit, 1 per answer hit, 5 for a phrase hit, cutoff at 0.4 of the top score. a single answer word still resolves.

a successful reschedule shows up in later `list_sessions` calls. escalate and feedback only log. each success appends to `actions_log.jsonl` with the action, details (including caller and role) and a timestamp from `meta.now`. task and feedback ids count the log, so they restart after `/reset`. repeating the same reschedule counts again, no idempotency key. `/reset` reloads data, drops mutations, clears the log and resets counters.

## messy data i fixed

duplicate `S057`; utc `S007`; stale `S006`; lowercase `st003` and `p001`; dd/mm dates `L006`, `L023`, `L042`; `ST015` with no roadmap; null notes on `S011`; conflicting `F002`/`F017` and `F003`/`F018`; internal `F020`/`F021`; cancelled `S009`; winter break from `F016`.

## non-goals

client supplies `caller_id` and `role`; the service trusts the pairing and still enforces the namespace and data relationships. no auth, rate limit, concurrency lock or cross-process persistence. data lives in memory and resets only on `/reset` or restart.
