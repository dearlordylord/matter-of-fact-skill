---
name: matter-of-fact
description: Review or revise artifacts for conversational residue and dependence on forgotten discussions, including prose, code, comments, names, and tests. Use when asked to remove conversational residue or produce a matter-of-fact artifact with no iterative prose; preserve functional constraints and intentional history.
---

# Matter-of-Fact Artifacts

Aim for a **matter-of-fact document, with no iterative prose**: present the
substance in terms the intended reader or maintainer can understand without
witnessing its preparation. Apply this to documents, code, tests, configuration,
and other authored artifacts. Here, *iterative prose* means wording that carries an editing
conversation into the artifact: rebuttals to unstated objections, unexplained
agreement, conversational replies, or narration of successive corrections.
It does not mean descriptions of iterative algorithms or intentionally recorded
history, experiments, and decisions.

## Review

Read the artifact in its intended role, including the relevant surrounding code,
contracts, and tests. Assess what its reader or maintainer needs, rather than
reconstructing the author's conversation. Conversation context may explain a
choice to you without making its purpose recoverable from the artifact and its
normal dependencies. Self-contained does not mean duplicating those dependencies.

For each possible finding:

- Identify the exact wording with its containing sentence or relevant code
  context. Separate the useful
  assertion from the suspected conversational frame; avoid condemning the whole
  sentence because one clause looks unnecessary.
- State the missing objection, question, agreement, or revision context the
  wording appears to rely on.
- Make the strongest local case for keeping it. Look for a definition, an API or
  safety boundary, a likely reader misconception, a meaningful distinction, or
  an explicitly introduced alternative elsewhere in the document.
- Report a finding only when that reader function is insufficient. Suggest the
  smallest edit that removes the dependency while preserving the assertion,
  scope, conditions, and uncertainty.

A contrast is not itself evidence of residue. “A reservation, not a purchase”
may answer an absent debate, or distinguish two operations whose consequences
the artifact explains.
A heading can supply a question without spelling it out. A decision record can
legitimately explain rejected alternatives. Evaluate the local purpose, not a
list of suspect words.

Describe the visible dependency without inventing a speaker, earlier claim, or
sequence of edits. A pronoun may have a local referent even when the surrounding
reply is unnecessary. Allow no findings. Keep the case for retaining a passage
as an evaluation step, rather than publishing a catalogue of rejected findings.

## Code and tests

Look for the same dependency in comments, identifiers, test descriptions, and
structure: unnamed opponents, names relative to a forgotten version, tests
explained only as “the corrected behavior,” or scaffolding whose sole apparent
purpose is to answer a past suggestion. Name the present domain role, invariant,
or observable behavior instead.

A historical origin is not a defect. A regression test can remain essential
after its motivating conversation is forgotten. An explicit negative assertion
can encode an important boundary. Assess the current contract before proposing
removal; conversational wording alone does not justify deleting executable code,
assertions, branches, or compatibility behavior. Preserve behavior when editing
expression. Treat suspected unnecessary behavior as a separate engineering
question requiring evidence and the appropriate verification.

## Deliverable

For a review request, return findings with:

- Exact quote and location, with enough sentence or code context to distinguish
  repeated wording.
- The missing context and why the artifact and its normal context do not adequately supply it.
- A minimal proposed edit.

Follow the requested output scope. For findings-only review, report supported
findings only; include uncertain author questions when requested or when a
material ambiguity prevents completing the task. Keep the review focused
on this editorial issue rather than expanding into general style criticism or speculative refactoring.
Reviewing does not authorize modifying the source or returning an unrequested
whole-artifact rewrite; a short replacement for the finding is sufficient.

For an authorized revision, prefer a deletion or local replacement that leaves
unaffected wording intact. Preserve relationships between claims as well as
individual facts: adjacent statements do not establish a causal explanation.
Preserve disputed meaning and executable behavior. Use the relevant checks for
code or test edits.
Write the resulting artifact as a coherent account of its subject. Put any
needed explanation of your edits in the accompanying response, rather than
inserting “now,” “as clarified,” or “we corrected” narration into the artifact.
Retain such temporal language where chronology is itself the subject.

Matter-of-fact tone preserves evidence, qualifications, unresolved questions,
and the author's level of certainty. It does not turn a proposal into an
established fact or erase useful rationale to make the prose sound definitive.
