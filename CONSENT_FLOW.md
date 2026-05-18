# Parent Consent Flow Specification

> **Version 1.0** · 2026-05-18
>
> This document specifies the consent workflow that must be followed before any EEG data is
> collected from a child under the NeuroDev protocol. The flow is designed to comply with
> GDPR (Article 8 — children's data), India's DPDP Act 2023 (Section 9 — children's
> personal data), and UNICEF's child protection principles. Implementers in other
> jurisdictions must verify local compliance.

---

## 1. Core principles

1. **Affirmative, written, parental consent** is required before any EEG data is collected.
   Implicit consent, silence, or pre-ticked checkboxes are never sufficient.
2. **The parent decides; the child assents.** For children old enough to express a
   preference (typically 4+), the operator must also obtain verbal assent. A child who
   visibly refuses overrides parental consent for that session.
3. **Granular by purpose.** Separate opt-ins for: (a) operational use within the school,
   (b) longitudinal analysis, (c) research sharing, (d) cross-border data transfer.
4. **Revocable at any time, without explanation.** Revocation must be honored within 30
   days for deletion and within 24 hours to block new sessions.
5. **No coercion.** Refusal of consent must not affect the child's access to school,
   meals, activities, or any benefit. This must be stated in the consent form.
6. **Plain language.** Consent forms must be written at a reading level appropriate to
   the local population, in the local language(s).

---

## 2. Required consent record fields

Each consent event must be stored as a record matching
`schema/consent-event.schema.json`. The minimum fields are:

| Field | Type | Notes |
| --- | --- | --- |
| `consent_id` | UUID | Unique identifier |
| `child_id` | UUID | Reference to child profile (pseudonymous) |
| `parent_name` | string | Name as written by the parent |
| `parent_relationship` | enum | mother / father / legal_guardian / other |
| `parent_contact` | string | Phone or email (used only for revocation) |
| `signed_at` | ISO 8601 timestamp | When consent was given |
| `signed_method` | enum | wet_signature / digital_signature / verbal_witnessed |
| `language_version` | string | e.g. `"en-IN-v1.0"`, `"hi-IN-v1.0"` |
| `purposes_granted` | array of enums | See §3 |
| `expires_at` | ISO 8601 timestamp | Maximum 1 year from `signed_at` |
| `revoked_at` | ISO 8601 timestamp \| null | Set on revocation |
| `revocation_reason` | string \| null | Optional, free text |
| `witness_name` | string | The operator who witnessed signature |
| `witness_signature` | string | Operator's signed identifier |

A scanned image or digital photo of the signed form should be stored separately and linked
to the `consent_id`, encrypted at rest.

---

## 3. Purpose granularity

The parent must opt in **separately** to each of the following purposes. Refusing one does
not affect the others.

| Purpose ID | Label | Description |
| --- | --- | --- |
| `operational` | "Use in my child's school" | Required for the protocol to run. Lets teachers see readiness scores during planning. |
| `longitudinal` | "Track over time at this school" | Stores biomarker history for week/month trends within the same school. |
| `research_local` | "Use for research at this school or partner institution" | Anonymized aggregates may be analyzed by named local researchers. |
| `research_shared` | "Share anonymized data with other research partners" | Anonymized data may leave the school to a named research consortium. |
| `cross_border` | "Allow processing outside [country]" | Required if data is processed by services hosted abroad. |
| `photo_video` | "Capture photos/videos during sessions for training operators" | Optional. Faces are blurred before any storage. |

If `operational` is refused, the child is not enrolled in the protocol at all.

---

## 4. The consent flow (step by step)

### 4.1 Enrollment day (one-time)

```
┌────────────────────────────────────────────────────────────────────┐
│  1. Operator meets with parent in person.                          │
│  2. Operator gives the parent a printed copy of the consent form   │
│     in the parent's preferred language.                            │
│  3. Operator reads the form aloud and answers questions.           │
│     (Required even if the parent appears literate — many parents   │
│     are uncomfortable saying they cannot read.)                    │
│  4. Parent ticks each purpose they grant. Optional purposes can    │
│     be left unticked.                                              │
│  5. Parent signs and dates the form.                               │
│  6. Operator witnesses, signs, and timestamps.                     │
│  7. Operator captures (a) the signed paper (b) the consent record  │
│     fields in §2 above, into the app.                              │
│  8. Operator gives the parent a stamped duplicate copy with a      │
│     revocation phone number and a written guarantee that refusal   │
│     has no consequences.                                           │
└────────────────────────────────────────────────────────────────────┘
```

A consent event is valid for at most **one year**. After expiry, no new sessions can be
recorded; the parent must re-consent.

### 4.2 Per-session check (every time)

Before the operator opens the recording screen for a child, the app must:

1. Look up the most recent consent record for that child.
2. Verify all of the following:
   - `revoked_at` is null
   - `expires_at` is in the future
   - `operational` is present in `purposes_granted`
3. Display a green "Active consent" indicator with the consent date and the purposes
   granted.
4. If any check fails, block the recording screen entirely. Show a clear message:
   *"Consent is required before recording. Please re-confirm with the parent."*

This check must happen on every session — caching consent state across days is not
permitted.

### 4.3 Child assent

For children old enough to express a preference, the operator says (in the local language,
adapted to age):

> *"We'd like to put this soft band on your head for a little while. It looks like a
> hairband and doesn't hurt. Is that okay with you? You can say no, or say stop at any
> time, and that's totally fine."*

If the child says no, refuses to put the headband on after two friendly attempts, or
becomes upset during fitting, the session is **aborted** and an `assent_refused` event is
logged. No EEG is recorded.

### 4.4 Revocation

A parent can revoke consent in three ways:

1. **In person** — they tell the operator. The operator marks `revoked_at` immediately.
2. **By phone** — using the number on their consent form duplicate. The receiving staff
   must verify identity (parent name + child name + school name) and mark `revoked_at`
   within 24 hours.
3. **In writing** — letter, email, or form. Same identity check, same 24-hour SLA.

Upon revocation:

- All future sessions are blocked immediately.
- Within **30 days**, all raw EEG and biomarker records linked to the child are deleted.
- Anonymized aggregates that already contributed to research datasets do not need to be
  individually retracted (this must be stated up front in the consent form).
- The revocation record is retained — it is itself a legal record.

---

## 5. Sample consent form language (English)

The text below is a starting point. It MUST be translated and culturally adapted, then
back-translated, before use in a non-English-speaking community.

```
─────────────────────────────────────────────────────────────────────
NeuroDev Brainwave Screening — Parent Consent

What this is:
We use a small, soft headband to look at your child's brain rhythms
during a short activity at school. It is painless and does not send
anything into your child's head. It only listens. Each session lasts
1 to 5 minutes.

What we look at:
We measure how calm, alert, and ready to learn your child is at the
time of measurement. We do NOT diagnose any medical condition. This
is not a medical test.

What we will keep:
Five numbers per session (calmness, focus, etc.) and the time and
date. We will keep the raw signal for at most 30 days, then delete
it. The five numbers may be kept for as long as you allow.

Your choices:
You decide what we may use the data for. You can say YES to some and
NO to others. Your child's place at this school is not affected by
your answers.

  [ ] OPERATIONAL — Teachers may use scores to plan activities.
                    (Required for participation.)
  [ ] LONGITUDINAL — Track scores over time at this school.
  [ ] RESEARCH LOCAL — Share anonymized data with named local
                       researchers.
  [ ] RESEARCH SHARED — Share anonymized data with research
                        partners outside this school.
  [ ] CROSS-BORDER — Allow processing outside [country].
  [ ] PHOTO/VIDEO — Capture photos/videos for training. Faces blurred.

You can change your mind at any time. To withdraw:
  Call ___________________  or  write to ___________________
Your data will be blocked from new sessions within 24 hours, and
deleted within 30 days.

Parent / Guardian:  _________________________________________
Relationship:       __ Mother __ Father __ Legal guardian __ Other
Signature:          _________________________________________
Date:               _________________________________________

Witness (Operator): _________________________________________
Date:               _________________________________________

This consent is valid for ONE YEAR from the signature date.
─────────────────────────────────────────────────────────────────────
```

---

## 6. Special situations

### 6.1 Single-parent and guardian cases

A single signature from a parent with legal custody, or from a legal guardian, is
sufficient. If custody is disputed, do not enroll the child.

### 6.2 State-run institutional settings (orphanages, shelters)

A child welfare officer or designated guardian per local law may sign. Implementers must
additionally seek IRB / ethics committee approval, and notify the relevant child
protection authority.

### 6.3 Children with disabilities

Consent and assent procedures must be adapted, with extra time and the involvement of any
trusted adult familiar with the child's communication needs. A child who cannot give
verbal assent may give nonverbal assent (calm acceptance of the headband). Visible
distress must always be respected as a refusal.

### 6.4 Emergencies and safety

If during a session the child shows acute distress, the operator must stop the session
immediately, remove the headband, comfort the child, and (if symptoms warrant) call the
child's parent and recommend medical evaluation. No EEG-based "diagnosis" is to be
communicated.

---

## 7. Operator obligations

Operators must:

- Never falsify a consent record.
- Never share consent forms or contact details outside the school's authorized staff.
- Never use the data for any purpose not on the granted list.
- Report any suspected misuse to the school administration and to the NeuroDev
  implementer.

A documented violation should result in immediate suspension of the operator's access to
the system.

---

## 8. Audit and retention of consent records

- Consent records (the structured fields and the scanned signature) must be retained for
  the full life of any data they authorized, plus 3 years.
- An auditor must be able to reproduce: *"for session X recorded on date Y, here is the
  consent record that was active and the purpose-IDs it granted."*
- Revocation records are retained for the same period.

---

## 9. Implementer checklist

Before deploying NeuroDev in a new community, confirm:

- [ ] Consent form translated and back-translated to local language
- [ ] Form reviewed by local legal counsel for data-protection compliance
- [ ] IRB / ethics committee approval obtained if any research purpose is offered
- [ ] Operator training includes consent-flow role-play
- [ ] Revocation channel (phone number + responsible staff) is live and tested
- [ ] Audit log is in place and tamper-resistant
- [ ] Data-deletion job verified to actually delete on revocation
