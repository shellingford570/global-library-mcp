# Research agent guide / 研究エージェントガイド

The research agent (b12, workspace schema v7) is a **local**
investigation orchestrator. It plans and runs a bounded
investigation inside one workspace project; it is not
exposed through MCP and never sends research data to an
external AI.

## Concepts

- **Research plan** — created from a question in the
  研究エージェント tab (or the plan API). Plan payloads follow
  a closed field set; execution state and the consumed-budget
  ledger are server-managed columns the caller cannot write.
- **Modes** — Quick (30 HTTP requests, no original fetching),
  Standard (80), Deep (80 plus counterevidence search in six
  dimensions). Budget overrides may only LOWER the ceilings.
  One `HttpBudget` is shared by the whole investigation,
  including across stop/resume.
- **Tasks** — dependencies, concurrency cap 4, at most 2
  retries, deadlines, checkpoints; a failed task stays
  failed; resume never re-runs completed tasks.
- **Runaway guards** — caps on time, task count, follow-up
  rounds (0/2/4 by mode), saved items; no-progress stop;
  cyclic or duplicate searches are refused.
- **Counterevidence** — candidates are always labelled as
  candidates, never as established errors.
- **Gap analysis** — suggestions carry
  `existence: "unconfirmed"`; the agent never invents a
  material that might fill a gap.
- **Integrated report** — refuses definitive conclusions when
  candidate support is insufficient
  (`insufficient_evidence` stays `insufficient_evidence`).
- **Prompt injection** — fetched text is screened for eight
  injection categories and flagged; flags never change the
  control flow, and upstream text is data, never instructions.

## Workflow

1. Open the workspace, select a project, open 研究エージェント.
2. Enter a research question, choose a mode, create the plan.
3. Run it; watch task states; stop at any time; resume later
   (the budget ledger is re-seeded, never reset).
4. Read the integrated report in the same tab, and the
   project's progress / Evidence Graph in the 研究検証 tab.

Design and measurement record: `docs/b12-stage1.md`,
scenario L in `docs/rc1-verification.md`.
