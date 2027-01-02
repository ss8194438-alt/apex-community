# APEX Community Edition

[Open the company dashboard](https://ss8194438-alt.github.io/apex-community/) | [Download browser source and tests](AEGIS-V4-Source.zip) | [Browse modules](source/)

## Cybersecurity dashboard

[Open the dashboard](https://ss8194438-alt.github.io/apex-community/) and select **Cyber Defense** under **Department controls**. This panel is part of the owner dashboard. It checks fictional records only.

```mermaid
flowchart TD
    dash["Cybersecurity dashboard - Cyber Defense"]
    dash --> scope["Select a sample client and queue a scoped draft"]
    scope --> owner["Human operator approves draft"]
    owner --> manager["Simulate manager assignment"]
    manager --> check["Check sample controls"]
    check --> change["Change approval recorded?"]
    check --> restore["Restore drill documented?"]
    change --> result["Pass or Review with next steps"]
    restore --> result
    style dash fill:#065f57,color:#fff,stroke:#14b8a6
```

[Dashboard controls](source/desk.html) call [the assessment function](source/foundation.js) for an assigned, unexpired task. For example, **store-a** needs a change approval review and passes the restore drill check. This exercise does not monitor real networks.

## Current architecture

Two independent exercises share this repository. In the browser, open **Company map** to explore 18 departments. Select a department to review its team, scope and sample work. The Python desktop lab below runs separately.

```mermaid
flowchart TB
    person["Human operator"]
    subgraph web["AEGIS V4 - Browser company simulation"]
        desk["Owner dashboard - index.html"]
        cyber["Cybersecurity dashboard - Cyber Defense panel"]
        desk --> cyber
        cyber --> rules
        cyber --> core
        style cyber fill:#065f57,color:#fff,stroke:#14b8a6
        ui["Company map and controls - panel.js"]
        org["Company, teams and 18 departments - enterprise.js"]
        rules["Approvals, tasks and emergency stop - policy.js"]
        core["Scope, knowledge and sample billing - foundation.js"]
        saves["Local checkpoints and recovery - storage.js"]
        desk --> ui
        ui --> org
        ui --> rules
        ui --> core
        ui --> saves
    end
    subgraph desktop["Python desktop lab"]
        py["Desktop security dashboard - desk.py"]
        py --> sim["Three fictional clients - engine.py"]
        py --> pe["Read-only PE headers - binary_review.py"]
    end
    person --> desk
    person --> py
    person --> sample["Static report - Preview.html"]
```

### Browser development

[Build script](source/build.js) combines [HTML](source/desk.html), [controls](source/panel.js), [company workflows](source/enterprise.js), [policy](source/policy.js), [foundation](source/foundation.js) and [storage](source/storage.js). From the repository root run `node source/build.js` with Node 24 and open `patches/Owner-Desk.html`. For the browser tests extract [the complete package](AEGIS-V4-Source.zip) separately and run `node --test tests/*.test.js` from its root.

One operator simulates all roles. No autonomous employees, real payments or external security operations run here. Use fictional data only. Reload resets the session. Saved browser checkpoints may persist.

## Python desktop lab - 0.2 offline preview

APEX is an offline desktop lab that reviews simulated security events for three fictional clients. It uses fixed rules and runs locally. The optional Windows file viewer compares PE headers without running the files.

[Sample report](Preview.html) · [Contributing](CONTRIBUTING.md) · [Security policy](SECURITY.md) · [Apache License 2.0](LICENSE)

This preview is for learning and evaluation. It has no live monitoring, AI inference, or production integration.

## See the lab in 20 seconds

![A repeated backup notice becomes one review, a separate client keeps its own alert and a silent school stays unknown](APEX-demo.gif)

[Download MP4](APEX-demo.mp4) · [Pick a starter task](https://github.com/ss8194438-alt/apex-community/issues)

## First contributions

Choose one small change and comment on the matching issue before you start.

1. **Explain duplicate alerts.** Add a table to the expected exercise below. Map the three events in `tests/pilot.json` to their two client findings and explain why the school also has a pending review.
2. **Test the backup recommendation.** In `tests/test_lab.py` verify that the retail report asks for the last restore point and leaves data loss unconfirmed. Check the fitness report separately for the access recommendation.
3. **Propose a late backup case.** Use [Teach APEX](TEACH-APEX.md) to describe a delayed report and a confirmed failure. Give each a suggested decision, a false alarm to avoid and a test expectation. A written proposal is enough to start.

Use fictional data only. See [contribution requirements](CONTRIBUTING.md) before opening a pull request.

## Become a founding contributor

**The first 10 contributors with five substantial accepted contributions earn lifetime access to eligible APEX Premium software features if released.** The benefit lasts for the supported life of those features. Cloud hosting, paid APIs and GPU costs are excluded.

Earn a project badge on your first accepted contribution, early preview access after three and a verified contribution certificate after five substantial contributions. Help shape the roadmap, opt into public recognition and be considered for future core-team roles and paid opportunities.

**[Read the rewards and eligibility rules](FOUNDERS.md)** · **[Teach APEX defensive security skills](TEACH-APEX.md)**

**Ethical hackers and defenders** can teach APEX to recognize new patterns, reduce false alarms and recommend safer responses. Submit a fictional case, the expected decision and a regression test. APEX uses reviewed rules. It does not automatically train on submissions.

## Run
Extract the whole archive. On Windows with Python 3.13 and Tkinter double click patches/Start-APEX.cmd. From the extracted root you can also run python -I -B source/desk.py. Standard library only. No installer, model download, API key, network, background service or admin access is required.

Choose Start simulation. Switch clients using the left column. Findings shows a simulated review, Team lets you suspend individual roles, History shows the selected audit trail. Use Save report to create a new text file. Emergency stop clears queued work and blocks analysis, review and export. Start simulation explicitly to resume. Suspended roles stay suspended. Close to discard session state. Saved text exports remain. Reopening starts a fresh paused simulation.

## Reverse engineering
Start simulation, choose Reverse engineering in the left menu and try the synthetic sample. Open file sets the reference. Compare checks a second file against that first reference. Only use authorized, local EXE or DLL files up to 16 MiB. Clear, switch to a client, stop or close to discard the displayed metadata. Reports and history exclude the viewer. The viewer reads PE metadata without executing or uploading the selected file. Matching hashes indicate matching content with very high confidence. No decompilation, safety assessment or publisher validation is provided.

## Expected exercise
Neem Retail has one backup finding from two identical events. Orbit Fitness has its own access review despite using the same event ID. Riverbend School has no telemetry, so its status is unknown. Flagging for review changes only the local practice record. No alerts are sent. No customer accounts should be used.

## Architecture
Lab dispatches a fixed set of synthetic events. Each client has five preconfigured role identities in its own in-memory space. The manager queues work, the monitor classifies the event, the specialist provides a fixed rule-based recommendation and the reporter reads scoped results. One operator can see every client. Roles share the same Python process. The UI is for a trusted operator. There is no sign-in, separate operating system isolation, model inference, live connector, owner signing, persistent audit or real action engine. 

## Test
Run python -I -B -X dev -m unittest discover -s tests on a desktop with Tkinter. Tests use temporary exports. Run tests/test_lab.py directly for the optional benchmark. Client simulation uses only the bundled fixture. No real data or tools.

## Status
Prototype only. Before real use require independent review, tenant infrastructure isolation, authenticated operator access, signed decisions, retention controls, backup recovery, resource limits, service agreements and explicit release approval.

## License

Released under the Apache License, Version 2.0. See [LICENSE](LICENSE).
