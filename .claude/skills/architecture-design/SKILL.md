---
name: architecture-design
description: Use when designing or reviewing module/service boundaries, dependency direction, capability abstractions, data ownership, or material architecture trade-offs.
---

# Architecture Design

Prefer boundaries based on business capability, ownership, change rate, scaling need, reliability isolation, and data responsibility—not fashionable topology.

Evaluate:
- modular monolith vs service split
- synchronous vs asynchronous interaction
- transaction boundaries
- dependency direction
- data ownership
- extensibility vs accidental abstraction
- operational cost

Read `references/capability-boundaries.md` when abstracting external infrastructure capabilities.

Decisions shared by several work items are recorded in the strategy's `Strategy.md` and made by the user (`prompt-driven-development` Strategy Artifact); a decision for one work item stays in that work item.

## Dependency Direction

| ID | Rule | Severity |
| --- | --- | --- |
| LY4 | Dependencies point inward. Nothing in the domain depends on the web or persistence layer. | Medium |

Severities follow `code-quality`; the stack skills hold LY1–LY3.
