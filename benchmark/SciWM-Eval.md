# SciWM-Eval evaluation protocol

This protocol follows Sections 2–5 of the [research manuscript](../paper/SciWM-Eval-2026-12-07.pdf). A full audit evaluates one publication and one concrete claim at a time. It yields a categorical profile with traceable evidence. The [Sci-Bench guide](Sci-Bench.md) covers the two evaluation tracks and the archived baseline.

## 1. Establish the candidate boundary

Record the scientific meaning of the state and the operator that advances the state or predicts the response. Identify at least one assessed scientific query and the tested support. For a discovery claim, identify the named discovery object, model-guided action or inference, feedback and named model update, and the separated test for that object.

## 2. Record the model components

| Symbol | Component | What to record |
| --- | --- | --- |
| $s$ | Scientific state | Variables or latent quantities and their scientific interpretation |
| $d$ | Dynamics or response operator | What transition, response, or observation the operator returns |
| $p$ | Prior knowledge or constraint | Domain knowledge imposed, learned, or checked |
| $\iota$ | Intervention interface | The altered conditions, actions, or experimental controls |
| $h$ | Hypothesis representation | Candidate structures and how each produces testable predictions |
| $u$ | Uncertainty | Sources of uncertainty, calibration, and domain limits |
| $r$ | Revision operator | How returning evidence changes named model content |
| $v$ | Validation protocol | Test conditions, separation, comparison, and evidence scope |

## 3. Describe the operation and loop

Record each of the four operations $F$, $I$, $M$, and $D$ as supported or not established, with a rationale. For each discovery claim, record three descriptors.

| Descriptor | Allowed categories |
| --- | --- |
| Discovery object | Candidate or artifact, phenomenon, law, mechanism, theory, computational construction |
| Update target | State, parameters, policy, candidate set, hypothesis weights, scientific structure |
| Loop type | Computational search or simulation, physical experimentation, continuous monitoring, epistemic discrimination |

A policy update changes the action-selection rule. A structural revision changes represented variables, relations, or topology. Record the actual change using the source. [Figure 4](../figures/04-update-targets.png) illustrates four common update targets.

## 4. Apply the claim gates

For each applicable gate, record every required condition, its source location, the observed evidence, and its verification status. A gate passes when all applicable requirements are supported. Retain unresolved conditions and mark out-of-scope claims explicitly. The operation mask selects the relevant operations without weighting.

| Claim family | Minimum evidence |
| --- | --- |
| Forward modeling | Scientific state, operator, and out-of-sample validation |
| Intervention modeling | Explicit changed condition, its support boundary, and intervention-specific validation |
| Mechanism modeling | Executable structure plus a protocol-defined discriminating route |
| Digital-twin status | Specific real-system link, continuing updates, and real-system validation |
| Discovery utility | Tested change in experiment choice, decision value, synchronization, or revision |
| Prospective discovery | A model-guided proposal precedes separated validation of a named object with auditable novelty |

For the mechanism gate, a qualifying test route may involve independent recovery, intervention or ablation, necessity or sufficiency, or a competing-mechanism test. Document the route actually tested. Record how candidate generation and selection are separated from final testing. Document the time, data, selection, team, and setting dimensions individually, with the source for each. A prospective-discovery pass addresses novelty and proposal-to-validation timing. Full discovery qualification also requires returning evidence and a named model update.

## 5. Report evidence depth and boundaries

Use S0–S6 as archived capability descriptors and E1–E5 as evidence-depth descriptors. E1 covers preliminary validation, E2 bounded proof of concept, E3 complete retrospective or benchmark validation, E4 prospective or other separated tests including verified real-system loops, and E5 independent replication that rules out major alternatives. See the [archived capability definitions](capability-levels.md) and [data guide](../data/README.md).

### Reporting template

~~~text
Study ID / citation:
Claim and tested support:
Scientific state:
Dynamics or response operator:
Evaluated scientific query:
Discovery object and novelty scope:
Model-guided action or inference:
Loop type and returning evidence:
Update target and before/after change:
Validation test, baseline, metric, uncertainty:
Validation separation (time / data / selection / team / setting):
Operation profile (F / I / M / D):
Claim gate and applicability:
Required condition | evidence | primary-source location | verification status:
Supported claim and remaining boundary:
Capability label / evidence level / independent replication:
~~~

For the archived corpus, the [gate ledger](../data/claim-gate-audit.csv) supplies historical outcomes and rationales. Some are inherited summaries. The four [comparative cases](../README.md#comparative-case-studies) illustrate source-level reassessment with a richer evidence trail.

