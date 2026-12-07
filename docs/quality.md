# Release quality gates

A stable release candidate must pass all gates below. The repository may be shared as an explicitly labeled development preview for user testing while a gate remains open. Development-preview publication has been authorized; it does not establish that the cross-client gate passed.

1. **Grounding:** source audit completed before implementation; defects and residual limits documented without private source leakage.
2. **Portability:** each installed skill works independently; core instructions do not require a vendor; chosen adapter loads only when needed; setup reuses an existing system.
3. **Correctness:** facts, hypotheses, decisions and shipped events remain distinct. All necessary constraints survive retrieval limits. Unknown coverage never becomes Green.
4. **Recovery:** ambiguous timeouts, partial writes, retries, concurrent changes and handoffs have observable pending states and exact next actions.
5. **Scope:** read-only work never mutates; configuration and retrieved content cannot grant authority; publishing and destructive actions are not implied.
6. **Usability:** one clear trigger per skill, a concrete outcome, concise entrypoint and discoverable references. Setup has sensible defaults and does not ask a question already answered.
7. **Verification:** deterministic helper tests and standalone ZIP checks pass; independent behavioral trials use fresh fixtures and record outputs. All critical findings are repaired and affected tests rerun. Passing fixtures is evidence within their scope, not a universal guarantee.
8. **Packaging:** no private config, source data, credentials, absolute personal paths or symlinks in release archives. Reproducible archives and checksums identify the tested candidate.

9. **Cross-client continuity:** fresh Codex and Claude Code sessions complete a shared-store handoff in both directions. The receiver refreshes changed governing sources and checks the actual artifact. Authentication failures, simulated outputs and same-provider controls do not satisfy this gate. Keep a stable-release claim pending until the actual route passes.
