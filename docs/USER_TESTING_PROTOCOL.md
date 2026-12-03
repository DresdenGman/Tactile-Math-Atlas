# User-testing protocol

A plan for a later study. It has not been approved by a school, a teacher, or an ethics board. It has not been run. The CSV files in `testing/` are headers only.

Print check, screen-reader scripts, and a transcriber packet are in [docs/testing/](testing/). They do not replace this protocol. Do not test with a minor unless the safeguards under "Who this is for" and "What a participant is told" are in place: written consent from a parent or guardian, assent from the student, and either of them can stop the session.

TODO(Dresden): name the supervising adult.

## Who this is for

High-school or early-college students who are blind or have low vision, and who are in or near a precalculus or statistics course. A comparison group of sighted students is optional and not required for the first round.

Target for a first round: 6 to 10 participants. That is a plan, not a number of people who have agreed.

Minors: a parent or guardian gives written consent, and the student gives their own assent. Either one can stop the session. Consent is not a one-time form buried in a permission slip. The script below says what will happen.

Adult students consent for themselves.

Do not recruit by promising a grade, a prize, or a college recommendation.

## What a participant is told

Read this aloud, and offer it in large print and as a file a screen reader can open.

> You are being asked to try some plastic plates with raised graphs and to listen to short recordings. This is not a test for a grade. We want to know whether the plates make sense. You can skip any plate. You can stop. Stopping will not be reported to a teacher as a failure.
>
> We will write down a code for you, not your name, and we will time a few tasks. We will not photograph your face. If you want a photo of your hands on a plate, we will ask again, separately, and you can say no.
>
> The plates are a prototype. They have not been checked by a braille transcriber. If a label feels wrong, that is useful information, not your mistake.

TODO(Dresden): where paper consent forms will be kept.

## Setup

- A table, the plates in the chain order, the legend first.
- Headphones or a speaker for the tone file. The participant chooses.
- A sighted facilitator who does not point at the plate unless asked. Pointing with a finger under the participant's hand, if they want it, is allowed. Describing the answer is not.
- A timer.
- The matching narration script, available but not played until after the unprompted tasks, so the recording does not give away the task.

Print the legend and the linear plate before any session. If those two fail on the printer, do not run the study on the renders.

## Tasks

Each task is one plate. Record times in `testing/trials.csv`. "Correct" is defined here so two facilitators mark the same way.

| Id | Plate | Ask | Correct |
|---|---|---|---|
| T1 | Legend | Find the home dome, then the word for the smooth cord. | Home dome, then the braille or the texture the participant names as the cord. |
| T2 | Linear | Find the origin. Say which way the cord goes as you move right. | Origin dome. "Up" or "higher." |
| T3 | Quadratic | Find the lowest point of the cord. | The origin, or a point they can show within about one tick of it. |
| T4 | Cubic | Say whether the left side is a copy of the right side or a flipped copy. | Flipped. |
| T5 | Trig | Which texture is sine? | The smooth cord. |
| T6 | Exp and log | Is the beaded line on both sides of the vertical axis? | No. |
| T7 | Tangent | Find the cone. Are the cord and the ladder the same kind of line? | Cone found. One curved, one straight. |
| T8 | Normal | Which texture is the tallest peak? | The ladder (half, sigma 0.5). |
| T9 | Binomial | Where is the tallest block? | The middle, at five, or the block they can show as tallest. |
| T10 | Paraboloid | Find the lowest point. | The center of the bowl. |
| T11 | Saddle | From the cone, does every direction go up? | No. |
| T12 | Zeta line | Find one cone. What is the cord doing there? | It meets the axis, or "it is zero." |

Stop the set early if the participant is tired. A partial session is data. It is not a failure.

Time-to-identify starts when the facilitator finishes the question and the participant's hands are on the plate. It stops when they answer or at 3 minutes, whichever is first. Three minutes without an answer is a timeout, recorded as not correct, not as a shameful number.

## Questionnaire

Ten original items, scored 1 (strongly disagree) to 5 (strongly agree). This is in the spirit of a short usability scale. It is not the System Usability Scale. The SUS items are John Brooke's and are not copied here. Cite Brooke, J. (1996), "SUS: a quick and dirty usability scale," if you discuss the idea. Do not call this score a SUS score.

Even-numbered items are negative, so a high total is not "good" until they are reversed. Reverse 2, 4, 6, 8, and 10 (a raw 1 becomes 5) before summing. The sum runs from 10 to 50. There is no benchmark yet. Do not compare it to a published SUS average.

1. I could find the start of the plate without being told twice.
2. I got lost between the title and the graph.
3. The cord was easy to follow with one finger.
4. The beads and the cord felt like the same line.
5. I could tell the axes from the function.
6. The braille was painful or unclear.
7. The spoken file matched what my hands found.
8. The tone file was confusing.
9. I would use another plate in this set.
10. I needed the facilitator to show me the answer.

Store answers in `testing/responses.csv`. Comments are optional. Do not press for a quote.

## What not to collect

- Names, student ids, school names, or addresses in the git repository.
- Photos of faces.
- Medical details beyond the coarse fields in the participant file (age band, whether they read braille, a short vision description they choose to give).

`testing/participants.csv` uses a code you assign on paper. The link from code to name stays offline.

## Analysis, when there is data

Report, for each task: how many participants, how many correct, the median time, and the number of timeouts. Report the questionnaire as a median per item, not only a total. Quote a comment only with permission, and only if it cannot identify the speaker.

Do not write "users preferred" from fewer than the people you actually had. Do not impute missing tasks. A timeout is a timeout.

If a plate is redesigned after the sessions, say so, and do not pool the before and after numbers.

## Files

| File | Columns |
|---|---|
| `testing/participants.csv` | code, age_band, reads_braille, vision_note, guardian_consent, assent_or_consent, session_date |
| `testing/trials.csv` | code, task_id, model_id, seconds, correct, timeout, notes |
| `testing/responses.csv` | code, item, rating_1_to_5, comment |
| `testing/consent_log.csv` | code, guardian_initials_on_paper, student_assent, facilitator, date |

"guardian_initials_on_paper" means the initials exist on a paper form, not that the initials are typed into git. The cell can be `yes` or `no`.
