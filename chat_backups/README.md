# Estifanos–Legehar chat backups

This folder preserves project context outside ChatGPT so work can continue if a chat is deleted or account access changes.

## What is saved now

Created on 2026-10-06 (Asia/Shanghai). This initial backup contains the user's project master instructions and an assistant-written project handover. It is **not a full conversation transcript or an account-wide export**. Older chats, attachments, and future messages have not been copied by this setup. No background chat sync is installed.

| File | Purpose |
| --- | --- |
| [PROJECT_MASTER_INSTRUCTIONS.md](PROJECT_MASTER_INSTRUCTIONS.md) | User-provided project instructions, retained as supplied. |
| [2026-10-06_PROJECT_HANDOVER.md](2026-10-06_PROJECT_HANDOVER.md) | Initial dated summary of priorities, repository findings, uncertainties, and next actions. |
| [2026-10-12_PROJECT_HANDOVER.md](2026-10-12_PROJECT_HANDOVER.md) | Follow-up project checkpoint. |
| [2026-10-17_PROJECT_HANDOVER.md](2026-10-17_PROJECT_HANDOVER.md) | Main project handover with repository state, network comparison, and validation priorities. |
| [2026-10-17_PROJECT_HANDOVER_1706.md](2026-10-17_PROJECT_HANDOVER_1706.md) | Stop-line decision: provisional 3.0 m setback and correct SUMO attribute to inspect. |
| [2026-10-17_PROJECT_HANDOVER_1943.md](2026-10-17_PROJECT_HANDOVER_1943.md) | Latest checkpoint for the 19:40 NetEdit candidate, Legehar connection findings, GitHub audit updates, and remaining validation blockers. |
| [2026-10-17_END_OF_DAY_CHECKPOINT.md](2026-10-17_END_OF_DAY_CHECKPOINT.md) | End-of-day stopping point and exact unresolved Legehar movement tasks to resume tomorrow; includes Git/PyCharm synchronization caution. |
| [2026-10-17_LEGEHAR_TLS_TARGET_INSPECTION.md](2026-10-17_LEGEHAR_TLS_TARGET_INSPECTION.md) | Read-only Legehar target-junction and lane-connection inspection. |
| [2026-10-17_UPLOADED_NETWORK_AUDIT.md](2026-10-17_UPLOADED_NETWORK_AUDIT.md) | Audit of the earlier 11:43 uploaded network candidate; retained as historical evidence. |
| [2026-10-17_UPLOADED_NETWORK_AUDIT_1940.md](2026-10-17_UPLOADED_NETWORK_AUDIT_1940.md) | Latest 19:40 NetEdit candidate audit, including 21 Legehar lane connections, missing documented movements, zero TLS, demand readiness, and promotion blockers. |
| [2026-10-18_VEHICLE_NETWORK_FIXED_TIME_BASELINE_AUDIT.md](2026-10-18_VEHICLE_NETWORK_FIXED_TIME_BASELINE_AUDIT.md) | Read-only review of Kebede Figure 4.14, the 90 s versus approximately 205 s timing discrepancy, current TLS absence, route/config readiness, and baseline blockers. |
| [2026-10-18_END_OF_DAY_CHECKPOINT_1721.md](2026-10-18_END_OF_DAY_CHECKPOINT_1721.md) | End-of-day checkpoint: source OSM signal tags, import settings, comparison of original/current networks, current Legehar movements, TLS import diagnosis, and exact next steps. |
| [2026-10-19_END_OF_DAY_CHECKPOINT_2126.md](2026-10-19_END_OF_DAY_CHECKPOINT_2126.md) | Honest end-of-day status of the local 188-second corridor candidates, their XML-only checks and limitations, the empty-run symptom, GitHub scope, and tomorrow's actual-demand/fixed-time validation plan. |
| [RESUME_PROMPT.txt](RESUME_PROMPT.txt) | Prompt to use when continuing in a new chat or account. |
| [../AGENTS.md](../AGENTS.md) | Guidance for assistants working in this repository, including checkpoint handling. |

## Save another session

In a project chat with access to this repository, ask:

> Back up this Estifanos–Legehar session to chat_backups. Save a dated handover with decisions, exact files and IDs, completed work, evidence, unknowns, and next actions. State whether it is a summary or a transcript, preserve older backups, and report the verified GitHub link.

Repository instructions ask future assistants working here to save checkpoints, but only an assistant that reads those instructions and has write access can do so. They do not capture every chat on the account. Check that a save actually succeeded.

For original messages, provide the selected conversation text or a ChatGPT export. Eligible personal accounts can request an export through Settings → Data controls → Export data. Download it while signed into the requesting account and check its contents. Export cannot recover an already-deleted chat. On this shared account, select the user's own Estifanos–Legehar conversations before uploading or committing anything; exclude other people's conversations and unrelated account data. Keep any full account export privately offline. Save important attachments separately and verify they can be opened.

## Continue in another chat

Download the master instructions and latest dated handover, upload them to a new chat, and paste RESUME_PROMPT.txt. Alternatively, give an authorized GitHub connector access and ask it to read those files.

An exported conversations.json file (or numbered conversation JSON files in larger exports) can also be uploaded for reference. Uploading a backup does not recreate the old chats, sidebar, or account settings.

## Independent protection

Deleting a ChatGPT conversation does not itself delete these GitHub files. Someone with repository write access can also alter the backup. A GitHub connection available through a shared ChatGPT login should not be treated as private from other users of that login. Keep another copy on a device or account controlled by the project owner.

Do not commit login credentials, access tokens, full shared-account exports, or other people's conversations. Retain dated checkpoints instead of overwriting the only copy.

## Official guidance checked on 2026-10-06

- [Exporting ChatGPT history and data](https://help.openai.com/en/articles/7260999-exporting-chatgpt-history-and-data)
- [Using exported conversations in another ChatGPT account](https://help.openai.com/en/articles/9106926-transfer-exported-conversations-between-chatgpt-accounts)
