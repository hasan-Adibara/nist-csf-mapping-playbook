# Framework mapping: CSF outcomes, ISO controls, ATT&CK behaviors -- an argument, not a lookup

A mapping spreadsheet cannot be tested, and that is the whole problem. This ISO 27001 control satisfies this NIST CSF subcategory, which maps to this MITRE ATT&CK technique -- every compliance effort I have audited starts with that fantasy, and it fails because the frameworks answer different questions at different altitudes. NIST CSF describes outcomes you want; ISO 27001 describes controls you operate; MITRE ATT&CK describes behaviors an adversary performs. Mapping outcomes to controls to adversary behaviors is not a join on a common key; it is a series of judgment calls, and the judgment is the entire point of the exercise. My thesis after years of sitting between GRC teams and red teams: the map is only as good as the person who has actually seen a control fail. What you build is not the spreadsheet -- it is a review process where someone with operator experience challenges every "covered" cell.

## CSF subcategories need evidence granularity, not control citations

The CSF functions decompose into subcategories like DE.CM-01 (networks monitored) or PR.AA-05 (access permissions reviewed). The lazy mapping writes a control ID in the cell and moves on. The mapping that survives an assessment writes three things: the specific implementation (this SIEM rule set covering this network segment), the evidence artifact that would demonstrate it (rule exports, alert samples, quarterly review minutes), and the known gap with its owner. The reason evidence granularity matters is that audit findings and adversary outcomes both live at the implementation level. A cell that says "SIEM, PR.AA-05, ISO A.5.15" tells an auditor nothing and tells an attacker everything about where to look. The cell format that works:

```
ID:        PR.AA-05 (access permissions reviewed)
Impl:      quarterly Entitlement review, AD + Jira, exported to GRC
Evidence:  2026-Q3 review sign-off (ref GRC-4471); sample of removed
           accounts vs HR leaver list
Gap:       service accounts excluded from review -- owner: IAM lead,
           ticket IAM-882, review date 2027-Q1
ATT&CK:    T1078 (valid accounts) -- detection state: tested-and-missed
```

When red-team engagements hit CSF-mapped organizations, the exploitable paths concentrate in cells that were mapped by citation rather than by evidence -- especially in Detect, where a product purchase gets recorded as an outcome achieved. A map's granularity decides whether it can be falsified, and a map that cannot be falsified cannot be improved.

## Green rot: the mental model for map decay

The decay problem deserves its own frame, and I call it **green rot**: in any framework map, the direction of least resistance is toward green, every cell drifts that way by default, and the rot is invisible precisely because the color never changes -- the cell stays "covered" while the thing it described quietly dies underneath it. The mechanics are worth spelling out because they are organizational, not technical. Nobody flips a cell to red deliberately; it happens through ordinary events -- a SIEM rule gets disabled during an upgrade and nobody re-enables it, the entitlement review owner leaves and the review runs on autopilot, a cloud migration moves the system the control described -- and in every case the cell's color, which is the map's only public claim, keeps asserting the old truth. The rot rate is uneven in a way that matters: detection cells rot fastest (rules and data sources decay in months), process cells rot at the speed of the process owner's attention, and policy cells barely rot at all -- which is why a map reviewed annually shows exactly the illusion its reviewers want. The countermeasure is not more audits; it is making decay visible and making green expensive. Visible: every cell carries a last-validated date and the artifact that validated it, so staleness is on the face of the document instead of implied. Expensive: flipping a cell to covered requires a second reviewer with operational knowledge to confirm the evidence exists, and the friction is deliberately placed on the optimistic direction -- the cheap direction in any framework exercise is toward more green, and friction there is the cheapest control available. The model also predicts where to spend review effort: rotate deep re-validation across the fast-rotting cells (detections, integrations, review processes) rather than re-reading the policy corpus that was never going to move.

## The ATT&CK column is where the map becomes offensive

Adding an ATT&CK column does something the compliance frameworks alone cannot: it makes the map testable. An ISO control or CSF subcategory can be "satisfied" by paperwork; an ATT&CK technique is satisfied by a detection that fires when the technique is performed. The working pattern is to pick the techniques relevant to your threat model -- for my telecom world that is a different list than a SaaS startup's -- and for each mapped technique record the validation state: tested-and-detected, tested-and-missed, untested. The gap between a CSF cell marked covered and an ATT&CK technique marked tested-and-missed is the single most valuable output of the whole exercise, because it converts a compliance abstraction into a detection-engineering backlog item. I have spent entire purple-team days whose only agenda was attacking the mapping: perform each mapped technique, watch which "covered" cells actually alarm. Those days find more real gaps than a year of compliance reviews. The day needs an operational harness or it degrades into a demo -- the working format is a runbook with per-technique entry and exit criteria:

```
# purple-day runbook entry (one per mapped technique)
technique:   T1558.003 (Kerberoasting)
target:      test SPN account "svc-lab-roast" (no prod creds)
execute:     GetUserSPNs.py corp.local/<testuser> -request
pass:        SIEM alert <id> fired, severity=high, in queue <= 15 min
fail:        ledger cell -> tested-and-missed, gap ticket created
rollback:    reset test account password, close lab ticket
```

The validation ledger is the map's honest core:

| ATT&CK technique | CSF subcategory | ISO evidence | Validation state | Artifact |
|---|---|---|---|---|
| T1558.003 Kerberoasting | DE.CM-03 | SIEM rule export | tested-and-detected | alert ref, run log |
| T1110 brute force | DE.CM-03 | vendor feature list | tested-and-missed | gap ticket DET-118 |
| T1078 valid accounts | PR.AA-05 | review minutes | untested | -- |
| T1190 exploit pub. app | PR.PS-01 | patch SLA report | tested-and-detected | purple log |

Follow the economics of those rows: the "tested-and-missed" and "untested" entries are where budget should flow, and the tested-and-detected rows are the justification you show the auditor.

## Where decisions happen: building and defending the map

The design tree starts with scope, and the first fork sets the map's fate. **Fork two: a vendor product claims ATT&CK coverage in its marketing matrix.** The tempting move is to import the vendor's coverage columns into your ledger -- free data, thousands of technique checkmarks. Wrong turn: vendor matrices answer "does the product have a feature relevant to this technique," not "does your deployment detect it in your environment," and importing them manufactures the exact false green the map exists to prevent. The right move is to treat vendor claims as candidate cells in the untested state and let the purple-team calendar decide when they earn a color. **Fork three: the purple-team day starts producing mostly misses.** The tempting move is to slow the cadence -- the failures look bad in front of leadership. Wrong turn: misses are the product; a testing program that stops when results look bad has been inverted into a demonstration program, and its cells are rotting from that day. The right move is to bring leadership the miss list as the deliverable it is: each tested-and-missed cell is a named backlog item with a technique ID, and the trend of misses closing over quarters is the only coverage graph worth presenting.

## Stop double-counting and start gap-hunting

The practical payoff of a three-way map is triage. The economic principle: every control should be traceable to an outcome (CSF), an adversary behavior it complicates (ATT&CK), and a compliance obligation it evidences (ISO). Controls that cannot be traced on all three axes are candidates for retirement, and the budget reclaimed is how you fund the gaps. I have never seen a security program with surplus budget, so the map is partly a reallocation instrument.

## Staleness should be visible on the face of the map

Maintenance mechanics decide whether the map survives its first year. Every cell carries a last-validated date and the artifact that validated it, so staleness is visible on the face of the document rather than implied. Validation events are pulled into the map automatically where possible -- purple-team execution records, incident postmortems, audit findings -- because manual re-entry guarantees decay. Where the map lives matters less than who reads it: I would rather have a modest spreadsheet the architecture review board opens every month than a polished GRC module nobody visits between audits. One pattern worth adopting from engineering practice: treat "coverage claims" like code and require a small review before a cell flips to covered -- a second person with operational knowledge confirms the evidence exists. 
The defender-side telemetry that keeps the map anchored is concrete: SIEM rule export diffs (rules added, disabled, or silently failing their scheduled test queries), purple-team execution logs keyed to technique IDs, and the incident register mapped to the techniques incidents actually used -- because a real incident is a validation event you did not have to pay extra for, and it should flip cells the same week. The rule-export diff is the one check that surprises people every time:

```
# detect silent rule decay: diff the live export against the approved set
curl -s "$SIEM/api/rules/export" | jq -r '.[].id' | sort > live.txt
sort approved-rules.txt > approved_sorted.txt
comm -23 approved_sorted.txt live.txt   # approved but not deployed
comm -13 approved_sorted.txt live.txt   # deployed but never reviewed
# either output is a map cell that flipped while nobody was watching
```

## Mappings rot at the speed of the environment

A tooling change, a cloud migration, an org restructure, or a new attack technique each invalidate cells silently, and a stale map is worse than none because it manufactures confidence. What keeps mine alive: the map is reviewed as part of the change process for major architecture shifts; purple-team results automatically flip technique cells to tested-and-missed; every audit finding or incident opens a review of the affected cells the same week. Ownership matters more than tooling -- each domain needs a named human who can be challenged, because unowned cells drift into fiction. Version the map and date every cell edit; when an auditor asks how current your compliance posture is, the answer should be a fact, not an aspiration.

One honest observation about year two. The most common failure after the first year is not rot of the data but rot of the argument -- the map keeps being updated by whoever maintains it, and the operator-level challenge that made it valuable stops happening because that person left. Budget the challenge, not just the spreadsheet: an hour a month from someone who breaks systems is what keeps a three-framework map from collapsing back into three parallel paperwork exercises. I got this wrong myself once -- handed over a map, watched it turn green, said nothing. It took one real incident to prove the difference between a map that was maintained and a map that was believed.

## Where mapping programs fail, and the recovery that saves them

The failure modes arrive with predictable shapes. **The board asks why so many cells are not green.** You notice in the first presentation of the validation ledger. Wrong recovery: launch a push to flip cells to covered before the next review -- the green rot accelerates under exactly this pressure. Right recovery: present the untested fraction as the work plan it is ("25 techniques unvalidated, here is the quarterly testing schedule that closes them") and let the color accumulate honestly; a map that went green in one quarter under pressure is a map nobody should believe in two. **The purple-team day produces all detections, zero misses.** You notice when the ledger stops moving. Wrong recovery: conclude the program works. Right recovery: distrust the instrument -- either the tests hit only pre-validated techniques, or the pass criteria are looser than the alert pipeline deserves; tighten the exit criteria (severity, queue time, correct rule ID) until misses are possible again, because a test that cannot fail is a demo. **A change window disables half the detection rules and the map does not hear about it.** Wrong recovery: add the map to the change-review checklist and hope. Right recovery: automate the rule-export diff on a schedule -- the diff catches the event within a day without depending on anyone's memory, and memory is exactly what failed. **The person who challenged the cells leaves.** Wrong recovery: assign map maintenance to whoever has capacity. Right recovery: rotate the challenger role across the senior team on a calendar, because the challenge is a skill the organization needs distributed, not a favor one person was doing. The common thread: every failure here hides behind a stable-looking artifact, and the recovery is always to re-expose the map to something that can contradict it -- a test, a diff, a skeptic.

## Steel-manning the defense: the strongest mapping program, argued honestly

The strongest version of this program I have seen: a scoped map of sixty to eighty subcategories at evidence depth; every detection cell backed by a purple-team validation record with entry and exit criteria; an automated rule-export diff running daily; incidents and audit findings flipping cells the same week; a challenger role rotated across senior operators; leadership briefed on the miss-closure trend, not the color distribution. Run against a real adversary, that program is genuinely hard to defeat: the map cannot drift silently, vendor checkmarks never earn colors without a test, and the coverage claims that survive are the ones a red team failed to slip past. I have lost arguments against programs built this carefully. The bypass evolution runs against what no map can see. First, the unseen technique set: the map validates the techniques the organization chose to test, and selection is a judgment an attacker does not honor -- the techniques absent from the threat-model list are unvalidated by definition. Second, the layer beneath the controls: the map validates SIEM rules, but the log source itself -- EDR agent version, firewall export schedule, cloud trail configuration -- sits below every cell, and its silent failure greens nothing because it was never a cell. Third, the social bypass: a program whose operators know the purple-day schedule learns which behaviors are safe during which weeks. Where the defense genuinely holds: it converts unknown gaps into known, owned, scheduled gaps, which is most of the distance between a program and a filing exercise. What it cannot do is validate what nobody thought to test, and the honest map says so in its scope statement.

## A full walk-through: one technique, from attack to map cell

One artifact: a single Kerberoasting request, T1558.003, against the lab SPN "svc-lab-roast".

1. Design. The runbook names the technique, the test account, the pass criteria: SIEM alert fired, severity high, queued within 15 minutes. Transition: an ATT&CK ID becomes an executable claim.
2. Execution. GetUserSPNs.py requests the service ticket; the DC issues an etype 23 TGS. Transition: the technique exists in the environment's telemetry for one moment.
3. Detection path. The 4769 event with RC4 encryption lands in the SIEM; the Kerberoast rule matches the downgrade condition. Transition: a log line becomes a detection decision.
4. Verdict. The alert fires at 14:07, queued at 14:12. Transition: the pass criteria are met -- the cell has earned its color.
5. Ledger update. The purple log, alert reference, and timestamp attach to the DE.CM-03 cell with a validation date. Transition: an event becomes a map claim with evidence.
6. Decay clock starts. The rule's data source, the DC's audit policy, and the analyst queue are now load-bearing for that cell, and none will announce their own failure. Transition: a validated cell begins rotating toward green rot.

Steps 3 and 6 are where the cell will actually die, and neither appears in any framework document.

## Actor tiers: three budgets, one framework map

Script kiddie: imports the vendor's ATT&CK coverage matrix, colors everything, presents a fully green map. The artifact looks perfect and tests nothing -- this tier is why complete maps deserve more skepticism than sparse ones.

Organized intrusion set: reads the map if they can get it -- a GRC share is rarely hardened like a crown-jewel store -- and selects techniques from the untested and tested-and-missed rows. The tell is the later incident that uses exactly the technique your own ledger marked as missed.

Advanced / resourced actor: assumes the map exists and avoids its validated rows, living in the technique space the threat-model list never covered -- living-off-the-land variants, trusted-binary abuse, supply-chain entry. That tier is the argument for a scope statement that names what the map does not cover.

## Detection engineering: one rule, honest false positives

```yaml
title: Detection rule disabled outside change window
id: 5f3a9c21-7b64-4e08-a2d9-14e6b8c05d73
status: experimental
logsource:
  category: webserver
  product: siem_api
detection:
  selection_action:
    http.method: 'PUT'
    url.path|contains: '/api/rules/'
  selection_state:
    http.request_body|contains: 'enabled: false'
  condition: selection_action and selection_state
tags:
  - attack.t1562.001
```

False-positive budget: legitimate emergency disables during incidents -- a few per quarter, each of which should be a documented exception anyway. I accept it because the rule watches the map's own load-bearing layer, and trusting the change process to notify the map owner is the exact memory failure the diff exists to catch. When a disable is legitimate, the alert becomes the exception's audit trail.

## What I would hunt next

Validation for the non-detection cells: purple days test DE.CM rows, but what tests a PR.AA review cell besides an audit? I want an operational probe that exercises the entitlement-review pipeline end to end with a canary account. Map-integrity telemetry: who watches the GRC system that holds the map -- its exports and edit logs are nobody's detection content today. Threat-model selection bias: an annual review of the technique list itself, asking what the industry saw attacked last year that the list still omits. And cross-organization mapping: your green cells depend on a supplier's unmeasured ones, and that is where I would build next.
A framework mapping is not done when every cell is filled -- it is done when testing it can produce results you did not expect, and there is a standing process that lets it say so out loud.

## Proof of concept

`v5-poc/nist-csf-mapping-playbook-poc.py` turns the ledger into a falsifiable object: each CSF cell carries its evidence artifact, validation state, technique, and last-validated date, and the POC computes the rot report -- stale fast-rotting detection cells, the tested-and-missed backlog with technique IDs, and vendor-imported colors that never earned a test. On the selftest ledger it exits 1 with:

```
[STALE] DE.CM-01 (detection): last validated 2025-03-01 -- rules rot in months
[MISS]  PR.AA-05 / T1558.003: tested-and-missed -- backlog item with technique ID
[VENDOR] DE.AE-02: colored from vendor matrix, no validation record
coverage: 4 cells, 1 stale, 1 missed, 1 vendor-imported -- 1 honest
verdict: friction belongs on the direction of green
```

Point it at the real ledger and the miss list is the quarterly backlog, not a color.

## The lab

`v5-lab/nist-csf-mapping-playbook-lab.yml` is a purple-team day against the map itself -- Wazuh as the detection cells' evidence source, an Atomic Red Team lab container performing each mapped technique, and the ledger updated from what actually fired. The Kerberoasting test flips its cell to tested-and-missed; the weekly rule-export diff is the automated green-rot alarm.

---

**Hasan Adibara** -- Pentest Team Lead (MTN Irancell), Red Team Operations, Web & Network Penetration Testing. PTES / OWASP / MITRE ATT&CK.

## Taking it further

### Where it breaks at scale
Framework cross-mapping is a translation exercise; the senior surface is *mapping as a decision-forcing function* — the CSF column that matters is not the one you have but the one the mapping exposes as empty, and the senior artifact is the gap list sequenced by the threat model, not alphabetically by control family. At scale the mapping's value is the conversation it forces between engineering reality and governance language, and the senior role is translator who refuses to let either side win by vagueness.

### The harder version
Two disciplines past the mapping: *the evidence-anchored implementation tier* (each "partially implemented" claim backed by the specific test or audit that demonstrated it — tier scores without evidence are aspiration levels), and *the regulator-audience translation* (the same gap list rendered in the vocabulary each audience — board, regulator, engineering — actually acts on; the senior deliverable is one truth, three languages). The advanced validation is a control-attribution drill: pick three incidents from the client's history and trace which CSF function should have intervened, and why it did not.

### The neighboring repos
The control-domain specifics live in the technical repos; the scoring method underneath pairs with `risk-assessment-method-notes`; the ISMS implementation frame is `iso27001-implementation-notes`; the telco-sector overlay is `telco-security-notes`.
