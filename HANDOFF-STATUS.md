# STATUS UPDATE - 2026-12-27

Decision: Member 1 is freezing active work. Known issues are documented in KNOWN_ISSUES.md in both repos. No retrain is planned. The CLEAR-vs-CR question for the lead is still open.

## Done (VERIFIED by git log / command output this session)
- Core main contains: model wiring (86389a9), dead model manifest/setup scripts removed (6a8016e), KNOWN_ISSUES model requirement (0128bed), README plus docs link (681184c). Working tree clean.
- Shell: working tree clean, no rebase in progress, no stub or conflict markers, tsc passes.
- Core adapter loads: startup log shows "fine-tuned adapter active". Adapter plus base load on the GPU.
- API key rotated; the key leaked in chat is dead. Do not paste bootstrap/start output unredacted.
- Shell-to-Core auth works with a valid key (POST /v1/auth/verify 200, gene search 200).

## Corrections to this handoff
- Run b700b96f (mammoth, 24 Dec) stored 1 strategy, not 10, and candidate_genes ['UCP1'].
- Last stored run 7644ff6f (27 Dec) was Gorilla gorilla "increase fertility rate", correctly refused. It was NOT the mammoth test.
- A mammoth run through Shell on 27 Dec was never recorded in Core's DB.
- ambiguity_status casing differs between stored rows ('clear' vs 'CLARIFICATION_REQUIRED').

## Still open / not verified
- Shell Graph and Strategies tabs on a COMPLETE run: not observed. Handoff item 3 stands.
- Shell Prisma errors P2024/P1017 after idle; one startup "[Database] Could not connect". Causes UNCONFIRMED. No retry logic in server/src/db/session-store.ts.
- Shell sends no scope; Core logs "using default scope=de-extinction". Effect on Conservation runs UNCONFIRMED.
- Rhino run INSUFFICIENT_EVIDENCE: cause UNCONFIRMED.
- Orchestrator calls validate() without objective/evidence (VERIFIED at orchestrator.py:494).
- Stale Running rows in Shell DB resume watchers at every startup.
- Team messages (lead, Members 2/3/5) not yet sent. API.md still unwritten; endpoints are POST /v1/auth/verify, GET /v1/search/species, GET /v1/search/genes, POST /v1/runs, GET /v1/runs/{run_id}, GET /v1/runs/{run_id}/stream.
- docs/oracle-api-reference.md encoding check inconclusive (first lines had no box characters).

## Last steps if resuming
1. Restart Core and Shell, add BOTH UCP1 and TRPV3 as chips, run the mammoth objective once, record the result.
2. Send the team message. 3. Rotate the key again if any output was pasted unredacted.

---

