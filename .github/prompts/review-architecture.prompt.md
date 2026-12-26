---
description: "Review architecture boundaries and distributed-system trade-offs."
argument-hint: "design, Plan, ADR, or changed architecture"
agent: "architecture-reviewer"
tools:
  - read
  - search
---

Plugin files: read this plugin's skills and templates only from the installed production-engineering-standards plugin running this command; never search plugin caches or read files from another installed version.

Apply `architecture-design` and `distributed-systems` where relevant. Evaluate concrete trade-offs; do not require microservices by default. Review architecture boundaries, distributed-system trade-offs, and material design decisions.

A strategy's `Strategy.md` can be reviewed before the user approves it: check its boundaries, dependencies, shared contracts, and architecture decisions.

This is an intermediate design review, not the Final Review of a work item (`prompt-driven-development` Final Review Authority).
