---
name: agentic-ai-engineering
description: Use when designing, implementing, testing, securing, or operating autonomous multi-agent AI solutions with Microsoft Agent Framework.
---

# Agentic AI engineering

## Required framework and architecture

- Use the official Microsoft Agent Framework Python package, `agent-framework`,
  for runtime agents, tool-using agents, sessions, and multi-agent workflows.
- Verify current package names and APIs against Microsoft Learn before designing
  or coding because the framework evolves.
- Prefer a Microsoft Agent Framework `Workflow` for every solution involving
  multiple agents, explicit routing, concurrency, checkpoints, durable state,
  retries, human approval, or consequential side effects.
- Do not introduce AutoGen, Semantic Kernel, LangGraph, CrewAI, or another
  agent framework as a parallel orchestration layer.
- A different framework requires a documented incompatibility, evaluated
  alternatives, and explicit human Tech Lead approval.

## Orchestration patterns to evaluate

Microsoft Agent Framework provides several built-in multi-agent orchestration
patterns:

- **Sequential**: agents execute one after another in a defined order when each
  stage depends on the previous stage's result.
- **Concurrent**: agents work independently in parallel when diverse analyses
  can be collected and aggregated.
- **Handoff**: agents transfer control to another specialist according to the
  evolving context.
- **Group Chat**: agents collaborate through a shared conversation for
  iterative refinement, review, or multi-perspective analysis.
- **Magentic**: a manager dynamically plans and coordinates specialized agents
  for complex, open-ended work whose execution path is not known in advance.

The engineering team must select and justify the appropriate pattern during
implementation. Evaluate task topology, required autonomy, ordering,
parallelism, shared context, termination behavior, human-in-the-loop needs,
failure isolation, latency, cost, auditability, and framework maturity. Patterns
may be composed when system boundaries require it, but no pattern is the
repository-wide default.

Whichever pattern is selected, specialist agents retain narrow responsibilities
and permissions, deterministic policy gates validate authorization and safety
invariants, and every loop has explicit completion and termination conditions.

## Autonomous behavior

- Agents must be capable of selecting and using authorized tools, requesting
  specialist work, evaluating intermediate evidence, and adapting their plan
  without a hard-coded script for every input variation.
- Preserve explicit human authorization for irreversible, financial,
  security-sensitive, or otherwise consequential actions.
- Make workflows resumable and idempotent so an interrupted or repeated run
  cannot duplicate side effects.
- Persist the agent, tool, input sources, structured output, decision, approval,
  and execution result needed for an auditable trace.

## Semantic text and document handling

- Delegate interpretation of unstructured or evolving text to an appropriately
  instructed LLM-backed specialist agent.
- For financial pages, filings, news, or research documents, use a dedicated
  agent such as a Financial Analyst to extract claims, entities, dates,
  uncertainty, provenance, and structured domain signals.
- Fetch and clean content with deterministic tools, then give the specialist
  the content, source metadata, and task. Do not encode business meaning in
  brittle page selectors, positional assumptions, keyword lists, phrase
  matching, or large regular-expression decision trees.
- Require typed structured outputs with source references, uncertainty, and
  validation errors. Treat model output as untrusted input at the next boundary.
- Keep deterministic code for stable machine-readable formats, schema
  validation, calculations, authorization, allowlists, risk limits, protocol
  handling, and safety controls. These invariants must not be delegated to an
  LLM.
- Put variable domain policy, prompts, model selection, thresholds, and source
  configuration in explicit configuration or source-managed artifacts rather
  than scattering literals through Python code.

## Runtime agent definitions

The custom agents under `.github/agents/` and skills under `.github/skills/`
define the software-engineering team only. They are not runtime application
agent prompts.

For every runtime agent introduced by the solution:

- create a source-adjacent `AGENT.md` containing its purpose, responsibilities,
  inputs, typed outputs, tools, permissions, collaboration rules, refusal and
  escalation behavior, termination conditions, and audit requirements;
- create or reference one or more source-adjacent `SKILL.md` files containing
  its reusable domain methods, quality rules, and tool-use guidance;
- store these artifacts in the application source tree, following the package
  layout, for example
  `src/<package>/agents/<agent-name>/AGENT.md` and
  `src/<package>/agents/<agent-name>/skills/<skill-name>/SKILL.md`;
- load prompts and skill content from packaged source artifacts rather than
  duplicating long prompt strings in Python;
- keep runtime definitions out of `.github/`, which is reserved for repository
  engineering agents and automation.

When the repository does not yet use a `src` layout, place the definitions
beside the runtime Python package and document the chosen convention.

## Quality rules

- Prefer an agentic solution for semantic, contextual, ambiguous, or
  tool-using work; do not simulate intelligence with hard-coded text rules.
- Do not use an LLM when a deterministic function can safely and completely
  implement a stable rule.
- Do not let model output directly authorize trades, bypass risk checks, select
  unrestricted tools, or trigger unvalidated side effects.
- Test orchestration paths, tool permissions, malformed model outputs,
  uncertainty, retries, interruption, resumption, duplicate delivery, and
  termination behavior.
- Evaluate specialist quality with representative domain examples, not only
  mocked model responses.
