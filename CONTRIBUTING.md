# Contributing to the NeuroDev Blueprint

Thanks for your interest in this blueprint. There are several ways to contribute, and not
all of them involve writing code.

---

## What this repository is — and isn't

This is a **methodology blueprint**, not a production system. The reference implementation
is intentionally small (a few hundred lines of Python) so anyone can read it end-to-end.
Pull requests that turn this into a "framework" or add abstractions for production use are
not what we're looking for.

What we **do** want:

- Corrections to the science (better citations, refined formulas, calibration data)
- Translation of `CONSENT_FLOW.md` and operator guidance into more languages
- Hardware adapters for additional BrainFlow-supported devices
- Bug fixes in the reference implementation
- Replications of the protocol in other languages (R, MATLAB, Kotlin, Swift, JavaScript)
- Field reports — what worked, what didn't, in real preschool deployments

What we **don't** want (in this repo):

- A web frontend
- A dashboard
- A database layer
- Authentication, multi-tenancy, or any SaaS-style infrastructure
- Heavy ML / deep learning models
- Anything that adds a new runtime dependency to the reference implementation beyond
  numpy + scipy

These belong in a downstream implementation. SkyBrain's commercial product is one such
implementation, and yours can be another.

---

## How to propose a change

### For documentation (Markdown files)

1. Open an issue describing the proposed change first if it's substantial.
2. Fork the repo, make the edit on a branch named `docs/<short-description>`.
3. Open a PR with:
   - A short summary
   - Citations for any scientific claim
   - Confirmation that the change works for the target audience
     (community health workers, not researchers)

### For the reference implementation

1. Open an issue describing the bug or improvement.
2. Fork and branch as `fix/<…>` or `feat/<…>`.
3. Run the existing examples to confirm output is still sensible.
4. Add or update unit tests if you've changed a biomarker formula.
5. Keep total line count of the reference implementation under ~500 lines. If your change
   would push it past that, propose it as an example or as a separate library, not as
   core.

### For schemas (`schema/*.json`)

Schema changes are versioned and breaking. Propose them carefully:

1. Open an issue with a use case showing why the new field/type is needed.
2. Bump the schema version in the `$id` field.
3. Provide a migration note in the PR description.

### For hardware adapters (`brainflow-example/` and beyond)

We'd love adapters for more devices. To add one:

1. Place the adapter under a new subdirectory: e.g. `muse-example/`, `cyton-example/`.
2. Include a `README.md` with:
   - Device model(s) tested
   - Required drivers / pairing steps
   - Channel-name mapping to T3, T4, O1, O2 (or substitutions and their justification)
   - Expected sampling rate
3. Demonstrate that the adapter produces the same biomarker outputs as the BrainFlow
   reference example, given the same input.

---

## Code style

For Python (reference implementation):

- Python ≥ 3.10
- Format with `black --line-length 100`
- Lint with `ruff`
- Type hints on all public functions
- No external dependencies beyond `numpy` and `scipy`

For JSON schemas:

- Use Draft 2020-12
- 2-space indentation
- All fields documented in the `description` keyword
- `additionalProperties: false` everywhere except where genuinely open

For Markdown:

- One sentence per line is fine; not required
- Headings: `#` for title, `##` for major sections, `###` for subsections
- Tables for any 3+ row enumeration

---

## Translating documentation

If you translate `CONSENT_FLOW.md`, `PROTOCOL.md`, or the consent form text:

1. Create a parallel file with a language code suffix:
   `CONSENT_FLOW.hi.md`, `PROTOCOL.bn.md`, etc.
2. Note the source-language commit hash you translated from.
3. Have the translation back-translated to English by a different translator before
   merging. Include the back-translation in the PR.
4. Date-stamp the bottom of the translated file. Translations decay; we need to know how
   stale they are.

---

## Reporting field experience

Real-world experience is the most valuable thing you can contribute. We collect field
reports as GitHub issues with the label `field-report`. A useful report includes:

- Country / region / setting type (preschool, anganwadi, NGO program)
- Number of children, age range, sessions completed
- Hardware used
- What went well
- What broke — practically, not theoretically
- Suggested protocol or formula changes, if any

Reports may be shared in aggregate in future versions of this blueprint, with
attribution if you wish.

---

## Code of conduct

This is a small, science-oriented community working with vulnerable children's data. We
expect:

- Respectful, constructive feedback
- Care with child-identifying information — never share sample data that could identify
  a real child
- Honesty about uncertainty — say "I don't know" when you don't
- Patience with non-experts — community health workers and teachers are first-class users
  of this protocol

Bad-faith participation (harassment, plagiarism, misrepresentation of data) will result
in removal.

---

## Getting in touch

- **Issues**: for bugs, schema changes, scientific corrections, field reports
- **Discussions**: for "I'm thinking about deploying this in X" conversations
- **Email**: research@skybrain.in for commercial inquiries, IRB collaboration, or
  sensitive matters

---

## License

By submitting a contribution, you agree that it will be licensed under the same terms as
the rest of the repository — Apache 2.0 for code, CC-BY 4.0 for documentation. You retain
copyright.
