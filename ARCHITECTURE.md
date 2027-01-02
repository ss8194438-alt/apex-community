# Architecture and boundaries

Arrows show the main path, not grants. Browser and desktop sessions are independent. In the desktop app a suspended role may return only by owner action. Revoked and retired roles are terminal.

## 1. Current desktop lab

```mermaid
flowchart TD
n0["Owner console"] --> n1["Control and approvals"] --> n2["Fixture provider"] --> n3["Python engine and PE sample"] --> n4["Local draft"] --> n5["Review"] --> n6["Local JSON"]
```

## 2. Target only

```mermaid
flowchart TD
n0["Saurabh"] --> n1["Owner control center"] --> n2["AEGIS"] --> n3["APEX Executive"] --> n4["Builders"] --> n5["Managers"] --> n6["Workers"] --> n7["QA and security"] --> n8["Owner approval"] --> n9["Delivery"]
```

## 3. Local owner

```mermaid
flowchart TD
n0["Profile passphrase"] --> n1["Company approval"] --> n2["Role approval"] --> n3["Task grant"] --> n4["Final release"]
```

## 4. Target independent AEGIS

```mermaid
flowchart TD
n0["Authenticated request"] --> n1["Scope and policy"] --> n2["Resource check"] --> n3["Action gate"] --> n4["Independent audit"]
```

## 5. Mock executive

```mermaid
flowchart TD
n0["Plan"] --> n1["Check same-client dependency"] --> n2["Queue"] --> n3["Assignment"] --> n4["Progress"]
```

## 6. Local builders

```mermaid
flowchart TD
n0["Company draft"] --> n1["Approved profile"] --> n2["Team"] --> n3["Inactive worker"] --> n4["Owner role approval"]
```

## 7. Local department registry

```mermaid
flowchart TD
 Executive --> D01["D01 Executive Operations"]
 D01 --> W1["Milestone brief"]
 Executive --> D02["D02 Cybersecurity Governance"]
 D02 --> W2["Consent checklist"]
 Executive --> D03["D03 Security Operations Center"]
 D03 --> W3["Alert report"]
 Executive --> D04["D04 Vulnerability Management"]
 D04 --> W4["Remediation register"]
 Executive --> D05["D05 Security Research & Training"]
 D05 --> W5["Exercise plan"]
 Executive --> D06["D06 Digital Forensics"]
 D06 --> W6["Evidence manifest"]
 Executive --> D07["D07 Incident Response"]
 D07 --> W7["Recovery plan"]
 Executive --> D08["D08 Reverse Engineering & Binary Review"]
 D08 --> W8["PE metadata"]
 Executive --> D09["D09 Software Engineering"]
 D09 --> W9["Change proposal"]
 Executive --> D10["D10 AI Engineering"]
 D10 --> W10["Model evaluation"]
 Executive --> D11["D11 Quality Assurance & Testing"]
 D11 --> W11["Acceptance record"]
 Executive --> D12["D12 Infrastructure & DevOps"]
 D12 --> W12["Recovery checklist"]
 Executive --> D13["D13 Data & Knowledge Management"]
 D13 --> W13["Source review"]
 Executive --> D14["D14 Client Services"]
 D14 --> W14["Client brief"]
 Executive --> D15["D15 Project Management"]
 D15 --> W15["Dependency report"]
 Executive --> D16["D16 Finance & Resource Management"]
 D16 --> W16["Capacity report"]
 Executive --> D17["D17 Marketing & Communications"]
 D17 --> W17["Announcement draft"]
 Executive --> D18["D18 Legal, Compliance & Ethics"]
 D18 --> W18["Privacy checklist"]
```

## 8. Local role

```mermaid
flowchart TD
n0["Inactive"] --> n1["Approved for simulation"] --> n2["Suspended"] --> n3["Reapproved for new work"]
```

## 9. Local job

```mermaid
flowchart TD
n0["Pending"] --> n1["Assigned"] --> n2["Drafted"] --> n3["Checked"] --> n4["Reviewed"] --> n5["Released"]
```

## 10. Local review

```mermaid
flowchart TD
n0["Draft checksum"] --> n1["QA replay"] --> n2["Security replay"] --> n3["Owner decision"] --> n4["Export"]
```

## 11. Mock provider

```mermaid
flowchart TD
n0["Worker"] --> n1["Fixture provider"] --> n2["Department result"]
```

## 12. Browser knowledge simulation

```mermaid
flowchart TD
n0["Card"] --> n1["Version and scope"] --> n2["Review"] --> n3["Search"]
```

## 13. Logical scoping only

```mermaid
flowchart TD
n0["Company ID"] --> n1["Fictional client"] --> n2["Department ID"] --> n3["Manager and worker"] --> n4["Task"]
```

## 14. Defensive lab

```mermaid
flowchart TD
n0["Fictional event"] --> n1["Rule classification"] --> n2["Finding"] --> n3["Recommendation"]
```

## 15. Local evidence

```mermaid
flowchart TD
n0["Transition"] --> n1["State digest"] --> n2["SQLite journal"] --> n3["Owner view"]
```

## 16. Activation

```mermaid
flowchart TD
n0["Dormant"] --> n1["Manual simulation"] --> n2["Stop"] --> n3["Dormant again"]
```

## 17. Resource check

```mermaid
flowchart TD
n0["Mock budget"] --> n1["RAM and disk check"] --> n2["Single foreground draft"]
```

## 18. Disabled plugins

```mermaid
flowchart TD
n0["Metadata"] --> n1["Reject permissions"] --> n2["Review only"]
```

## 19. APEX CONNECT planned only

```mermaid
flowchart TD
n0["Opt in"] --> n1["Consent"] --> n2["Scoped collaboration"] --> n3["Revocation"] --> n4["Audit"]
```
