# Agentic indirect procurement – live architecture flow

A Streamlit app that walks one indirect-procurement request (an external consultant at about EUR 45,000) end to end through the proposed agent architecture: intake, sourcing, award, order and close. Along the way it shows two human approval gates, policy permit and deny decisions, identity propagation and a deterministic quote-scoring step. It also has an alignment board for the architecture layers and decisions.

This is a simulation. It calls no cloud, API-management or ERP system, and all IDs, amounts, token counts and costs are sample values. Labels are generic by default; the sidebar toggle "Show vendor product names" switches them to vendor names.

## Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Tabs

- **Block architecture**: layered target architecture for the indirect procurement agent, from the user layer to the systems of record. It shows the UAT and production accounts, the GitLab delivery pipeline, where rules and governance live, and the open decisions O1–O8. Downloadable as SVG.
- **Who owns what**: every component classified as dedicated to the agent, shared platform (with the slice each agent gets) or existing enterprise system. Data in `scopes.py`; view in `allocation_diagram.py`.
- **Architecture review**: infrastructure, AWS, AI, SAP and indirect procurement review (`REVIEW.md`).

- **Live flow**: step through the request with Step, Play or Run to next stop, and click Approve or Reject at each gate. The sidebar switches the scenario between budget available or exhausted, and with or without a prompt injection in a supplier quote. Each step shows who decided it (LLM, deterministic rule, human, policy or platform), the acting principal, the policy decision, the data passed and the architecture decisions the step depends on.
- **Architecture alignment**: set each layer to Aligned, Needs validation or Gap, with notes.
- **Decision board**: decisions D1–D9 with status, owner role and notes, plus a count of the flow steps that depend on each one. Save writes `board_state.json` next to the app, which is shared by everyone using the same instance. You can also download the board as JSON or as a Markdown summary.

## Files

- `flow_engine.py`: the flow, its branches, the scoring and the diagram generation. It is pure Python and testable without Streamlit.
- `app.py`: the Streamlit UI.

## Colour scheme (all diagrams)
Colour means ownership only: blue thick border = dedicated to the agent, green = shared platform (one per account), grey = existing enterprise system, white dashed = people. Each box also carries a DEDICATED / SHARED / EXISTING label, so it reads without colour. Connections are drawn in one ink colour and differ by line style.

## Reference topology and deployment model
- `topology_diagram.py` draws the one-agent reference topology (with an 11-step worked example) and the recommended deployment model. Static copies: `reference_topology.svg`, `reference_topology_vendor.svg`, `deployment_model.svg`.
- `DEPLOYMENT_OPTIONS.md` compares deployment options and records the recommendation (decisions D10, D11 on the Decision board).
- Proposed design for evaluation; not an approved or tenant-verified architecture. Product-behaviour assumptions must be verified against vendor documentation.

## Deploy and run locally
See `DEPLOY.md` (Streamlit Community Cloud, Windows bundle via `run_windows.bat`, run from source). `python bundle.py` builds `dist/arch_flow_windows.zip`.

## Separate instance or shared, by product
`scopes.py` is the single source of truth for who owns what. Two views read it: **Who owns what** (by component) and **Separate vs shared** (by product: AWS, Portkey, Databricks, SAP/Apigee, Microsoft, GitLab, others), which says for each product whether the agent needs its own instance, gets its own slice of one shared instance, or just consumes an existing system. Open choices are decisions D12 and D13 on the Decision board. Product-behaviour statements must be verified against vendor documentation.

## Diagram viewer
Diagrams open in a pan, zoom and full-screen viewer (`viewer.py`, an in-page Streamlit component, not an iframe). Full screen uses a page overlay that always works, and the browser's own full screen when allowed. Ctrl + scroll or pinch zooms; plain scroll moves the page; Esc leaves full screen.
