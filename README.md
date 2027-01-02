# APEX AEGIS — Enterprise AI Cybersecurity

Founder and human owner role: Saurabh. Apache-2.0. Offline single-operator development lab. All inputs are fictional. No real monitoring, background execution, payments or external AI calls.

[Open the browser exercise](https://ss8194438-alt.github.io/apex-community/) · [Owner console source](source/owner.py) · [Task tests](tests/test_control.py)

## Approved workforce runs

[Planner and role prompts](source/workforce.py) · [Queue](source/dispatch.py) · [Regression tests](tests/test_workforce.py)

1. Create and approve a company using the desktop steps below. Select the fictional client and one of six project templates. **Project** drafts a dependency chain and creates missing roles inactive. Existing team permissions are retained. The stages list shows the department, status and predecessor for each task.
2. Select the first department, approve its role, select the task, enable Simulation and approve five minutes. A subsequent stage requires the previous stage to be released. You may approve independent tasks individually.
3. **Batch** runs up to ten already approved tasks for the current company and client, one subprocess at a time. Incident response, SOC, governance, infrastructure and QA get priority. Review the job list before confirming. The default uses deterministic specialists. **GGUF** instead requests explicit consent for optional model inference. Neither runs on startup. A worker gets a fixed fictional assignment, up to four scoped topic references and no execution tools.
4. Inspect the selected draft before QA, Security and Release. These gates stay manual. A changed inbox blocks approval of stale drafts. Cancel and replan affected work. Use **Stop All** to terminate the current batch and cancel open tasks. A failed batch retains earlier drafts and never resumes automatically.

```mermaid
flowchart TD
 Owner --> Plan[Executive project plan]
 Plan --> Team[Department manager and specialist]
 Team --> Grant[Human task grant]
 Grant --> Batch[Priority queue]
 Batch --> Worker[One short-lived process]
 Worker --> Rules[Offline fixture results]
 Worker --> Model[Optional local GGUF notes]
 Rules --> Review[QA and security checks]
 Model --> Review
 Review --> Release[Owner decision]
```

**Optional model path, experimental.** On a separate capable development machine use a trusted local GGUF file and a reviewed compatible installation of llama-cpp-python in the same Python environment. No weights or third-party binaries are distributed. Enter a SHA256 digest from a trusted independent source. The adapter checks file format, hash and memory headroom, then uses two CPU threads, no GPU layers and a 120-second job limit. The executive, manager, specialist and critique roles share one model in sequence. Only notes are generated. Text cannot change permissions or submit work. Keep model files on trusted local storage. A subprocess is not a security sandbox. Stop if model provenance or isolation is uncertain. Real weights, native bindings and GUI interaction have not been verified. A failed model request never silently switches to rules.

## Desktop additions

**Next Draft** processes one already authorized job within the selected company and client. **Classify** after drafting and before QA runs a small local naive Bayes classifier on the fictional event. It can suggest a topic or abstain. It cannot grant permissions or release anything. This tiny curated example has no measured production accuracy.

**Share Summary** after release sends only an output label and reference between approved departments in the same client profile. Create and approve the destination team first. Enter its ID, for example D11. Check Incoming in that department. Withdraw removes current visibility. Suspension or Stop also clears the offer. This is local within the lab. There is no remote agent service.

## Start here

1. Extract the complete archive to a clean directory. Use Python 3.13 with Tk on Windows. From that directory run `python -I -B source/start_owner.py`. No package install or API key. Start with a new unused SQLite filename outside the project. Set a unique local passphrase. The database is **not encrypted**. Never share it, backups or reports.
2. Select **Company**, accept the suggested name, then **Approve Company**. Choose **store-a** and **D03 Security Operations Center**. Choose **Team** to create the manager and inactive specialist. **Approve role** allows simulation.
3. Choose **Plan**. Leave dependency blank for the first job. For a dependent task, specify the earlier task ID from the same company and client. A prerequisite must be released first.
4. Choose **Simulation** and **Approve 5 min**. Inspect the worker and assignment. Choose **Mock draft**, **Qa**, **Security**, **Release** and confirm. **Export** creates a new local JSON file. Expect one fictional backup alert. D08 includes the inert PE sample. D11 records evidence checks. All 18 templates use deterministic examples.
5. **Stop All** cancels unfinished work and suspends roles. **Simulation** and **Approve role** allow new plans. Revoke and retire are terminal for this profile slot. Backup uses a new file. Close the app, duplicate a trusted backup, choose No at startup, then open the copy. Reopening always starts dormant, with zero usable grants. Recheck approvals manually before resuming. Never restore an old file as proof of current authority.

[Architecture](ARCHITECTURE.md) · [Review matrix](STATUS.md) · [Testing](TESTING.md) · [Security](SECURITY.md)

## Three distinct interfaces

- **New desktop console** above combines source/control.py, source/operations.py and source/registry.py with Python simulation and PE inspection. One foreground operation at a time. A profile starts with ten mock work units, charged at first authorization. Approval expiry applies to work, not readback. The operator can inspect all fictional clients.
- **Earlier Python exercise** retains source/desk.py and patches/Start-APEX.cmd. It has separate state. Its viewer reads authorized local PE metadata. The new console uses only the built-in inert sample.
- **Browser exercise** uses index.html or patches/Owner-Desk.html. See [browser notes](BROWSER.md) and the [browser source and tests](AEGIS-V4-Source.zip). Its company map, knowledge cards and invoices use the legacy department catalog and browser storage. The new registry uses stable D01–D18 identifiers. Do not interchange indices or checkpoints. GitHub Pages serves only the browser exercise. It cannot run Python.

## Boundaries

The passphrase verifies a local profile. It does not establish a person's identity. One operator simulates all roles. QA and security recheck deterministic outputs in the same process. No independent reviewer, remotely protected audit, signed authority, OS sandbox or real tenant isolation. Checksums detect accidental edits, not a local writer or rollback. The five-minute grant uses the process monotonic clock. Close the console before sleep. Stop is cooperative between foreground actions. Failed transitions roll back and denied attempts are not durable audit entries. Do not use for customer data, incident response or unattended operations.

No credentials, local profiles, real client examples, private approval modules or model output are included. Keep data outside the repository. Do not merge this directory over a live checkout. Compare paths and review changes first.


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
