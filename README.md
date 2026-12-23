# Ops Agent — human-gated IT support workflow

A local Python/SQLite application that investigates synthetic support tickets through allowlisted tools and creates durable resolution proposals. A human operator, not the agent, can approve or reject a proposal. Includes a real optional OpenAI function-calling path and a read-only MCP server.

## Discovery brief
A service desk wants an agent to close tickets. Closing tickets automatically is risky; start with reducing time to prepare resolutions, retaining accountability for closure. Stakeholders: support lead, network engineer, security and operations. Ask about existing ticket APIs, permissions, incident SLAs, escalation rules, audit retention and false-closure costs.

**Success criteria:** zero agent-initiated closures; all proposed resolutions reviewed; measure median time from request to approved resolution and acceptance rate against a manual baseline. Targets are hypotheses, not measured client results.

```mermaid
flowchart LR
  U[Request] --> A[Bounded agent]
  A --> L[Read ticket tool]
  L --> DB[(SQLite)]
  A --> P[Proposal tool]
  P --> DB
  H[Human reviewer] --> R[Review transaction]
  R --> DB
  M[MCP host] --> L
  A --> T[Trace counters]
```

## Run (Python 3.11+; no dependency for offline path)
```bash
python -m unittest discover -v
python agent.py demo
python agent.py metrics
# copy proposal_id from demo output
python agent.py review PROPOSAL_ID approve --reviewer local-operator
```
The demo uses a scripted model, not live inference. Running it again after approving the ticket will show that it is closed. Use a fresh `--db` before the subcommand for a fresh run.

### Real LLM / MCP (optional)
```bash
pip install -r requirements-live.txt
# set OPENAI_API_KEY and OPENAI_MODEL to an available tool-capable model
python agent.py ask "Investigate T-101 and propose next steps"
python mcp_server.py
```
For an MCP host, configure a stdio server with command `/absolute/path/to/venv/bin/python`, args `[/absolute/path/to/mcp_server.py]`, and env `SUPPORT_DB` pointing to the same database. Only lookup is exposed; the agent's write proposal tool is local. See https://py.sdk.modelcontextprotocol.io/v1/ for SDK v1 setup. Live model and MCP transport require external setup and were not exercised in the offline test environment.

## Architecture decision record (ADR-001)
Use one bounded agent with two narrow tools instead of multi-agent orchestration. The model can interpret requests; deterministic code validates schema, prevents repeat tool calls, limits six rounds/four calls per round and owns state transitions. SQLite gives durable, transactional approvals and is adequate for a local prototype. The human review command is a separate path. The model's final prose is untrusted; inspect structured tool results for state.

**Failure modes:** unknown tools, invalid arguments, duplicate proposals, stale ticket state, competing approvals, context changes and model loops. The regression suite exercises these. Trace counts, average per-event duration and token usage (live mode only) are persisted without raw prompts. No external ticket system, auth or actual data is used. Local reviewer names are assertions, not authenticated identities. Production requires SSO/RBAC, isolated service identities, encrypted storage, real audit integrity, rate limits, retries/idempotency at vendor boundaries, adversarial evaluation and review UI.

## Delivery
GitHub Actions runs offline regression tests; Dockerfile runs the scripted CLI. Live model cost is not estimated; collect actual usage and price using the provider's current rates. No performance or ROI claims based on synthetic runs. This is an AI-assisted portfolio starter; review, modify, run and document your own contributions before presenting it as your work.
