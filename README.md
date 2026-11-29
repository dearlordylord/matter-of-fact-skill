# Matter-of-Fact

An agent skill for reviewing conversational residue in documents, code, comments,
names, and tests. Help an artifact stand on its own without erasing useful
distinctions, intentional history, uncertainty, or executable behavior.

Use it when an artifact continues a discussion its future reader did not see:
unnamed objections, unexplained agreement, revision narration, or names relative
to a forgotten version. A contrast or a regression test is not a problem merely
because it originated in a discussion.

## Install

The skill is in [`skills/matter-of-fact`](skills/matter-of-fact). Ask Codex's
`$skill-installer` to install that directory from this GitHub repository.
Alternatively, copy that directory into your agent's supported skill directory.

## Use

```text
$matter-of-fact
Review this artifact for conversational residue. Findings only.
```

```text
$matter-of-fact
Revise this artifact to stand on its own. Preserve its contracts and uncertainty.
```

Review produces located quotations, an explanation of the missing context, and
minimal proposed edits. Revision applies supported edits within the requested
scope. Neither mode justifies deleting executable behavior solely because its
wording sounds conversational.

## Examples

The [example set](examples/cases.json) is newly invented for this repository,
using everyday situations. It contains both removable conversation and useful
contrasts or history that should remain. Expected outcomes are editorial
criteria, not an infallible detector or benchmark score.

## Limits

The skill cannot establish an author's actual conversation history. Models may
misread a locally understandable reference or strengthen a claim while rewriting
it. Check the meaning of proposed edits. No superiority over a direct review
prompt is claimed.

## Research

- [Comparison with No Negative Echo and Humanizer](research/head-to-head.md)
- [Related skills and approaches](research/prior-art.md)
- [Skill validation](research/skill-validation/README.md)

The published evaluation cases are synthetic. They do not contain private work
artifacts. Findings describe the checked versions and do not establish universal
accuracy or superiority.

## License

[MIT](LICENSE).
