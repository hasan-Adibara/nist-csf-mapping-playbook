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

## The operator's decision path: building and defending the map

The design tree starts with scope, and the first fork sets the map's fate. **Fork one: how many CSF subcategories do you map?** The tempting move is all of them -- completeness reads as rigor, and CSF 2.0's hundred-plus subcategories look achievable when each is "just a join." Wrong turn: completeness at citation depth produces a map nobody can falsify, which is a filing exercise wearing a methodology costume; my working maps cover the sixty to eighty subcategories that carry the organization's actual risk, each at evidence depth, and skip the rest explicitly -- an empty cell that says "not mapped, not assessed" is more honest than a citation pretending otherwise. **Fork two: a vendor product claims ATT&CK coverage in its marketing matrix.** The tempting move is to import the vendor's coverage columns into your ledger -- free data, thousands of technique checkmarks. Wrong turn: vendor matrices answer "does the product have a feature relevant to this technique," not "does your deployment detect it in your environment," and importing them manufactures the exact false green the map exists to prevent. The right move is to treat vendor claims as candidate cells in the untested state and let the purple-team calendar decide when they earn a color. **Fork three: the purple-team day starts producing mostly misses.** The tempting move is to slow the cadence -- the failures look bad in front of leadership. Wrong turn: misses are the product; a testing program that stops when results look bad has been inverted into a demonstration program, and its cells are rotting from that day. The right move is to bring leadership the miss list as the deliverable it is: each tested-and-missed cell is a named backlog item with a technique ID, and the trend of misses closing over quarters is the only coverage graph worth presenting.

## Stop double-counting and start gap-hunting

The practical payoff of a three-way map is triage. When a gap is found -- say, during incident response you discover nobody can produce an access-permission review -- the map tells you at once which ISO statements, which CSF subcategories, and which ATT&CK-relevant detections are affected, so one remediation effort fixes three framework appearances. This is the cure for the two classic GRC diseases: audit fatigue from answering the same question three ways, and control theater where a control exists to satisfy a checklist nobody connected to an outcome. The economic principle: every control should be traceable to an outcome (CSF), an adversary behavior it complicates (ATT&CK), and a compliance obligation it evidences (ISO). Controls that cannot be traced on all three axes are candidates for retirement, and the budget reclaimed is how you fund the gaps. I have never seen a security program with surplus budget, so the map is partly a reallocation instrument.

## Staleness should be visible on the face of the map

Maintenance mechanics decide whether the map survives its first year. Every cell carries a last-validated date and the artifact that validated it, so staleness is visible on the face of the document rather than implied. Validation events are pulled into the map automatically where possible -- purple-team execution records, incident postmortems, audit findings -- because manual re-entry guarantees decay. Where the map lives matters less than who reads it: I would rather have a modest spreadsheet the architecture review board opens every month than a polished GRC module nobody visits between audits. One pattern worth adopting from engineering practice: treat "coverage claims" like code and require a small review before a cell flips to covered -- a second person with operational knowledge confirms the evidence exists. That friction is deliberate, because the cheap direction in any framework exercise is toward more green, and friction on the direction of optimism is the cheapest control available.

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

A framework mapping is not done when every cell is filled -- it is done when testing it can produce results you did not expect, and there is a standing process that lets it say so out loud.

---

**Hasan Adibara** -- Pentest Team Lead (MTN Irancell), Red Team Operations, Web & Network Penetration Testing. PTES / OWASP / MITRE ATT&CK.
