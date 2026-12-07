## Pulse, medium evaluation: no score (the run's capture missed the Lens)

**Panel score:** not available. Both judges withheld every score.

> Critic: "This run trained the floor tiles and nobody else."
> Scientist: "One nicely lit floor, zero manikins."

| Judge | Global | Alignment | Interaction | Spatial | Assets | Visual | Cognitive |
|---|---|---|---|---|---|---|---|
| critic | Not assessed | Not assessed | Not assessed | Not assessed | Not assessed | Not assessed | Not assessed |
| scientist | Not assessed | Not assessed | Not assessed | Not assessed | Not assessed | Not assessed | Not assessed |

**What happened**
- The evaluator's overview frame showed only the preview floor (F1).
- I retried with a reset, refresh and kneel; the result was the same.
- The Lens log says the stage was placed (floor y = 2.5).
- So the cause is unresolved: either the preview camera sequence or a placement edge case.
- Pinches ran at about 26/min, limited by tool latency (F2), so the coaching state wasn't reached.

**Outside this run (not scored here)**
- LEAF `first_response_drill` passed 3/3 in a row on the final build (`evidence/leaf/runs-16-18.log`).
- A recorded take shows the whole drill working (`evidence/recording/raw.mp4`, `evidence/gallery/`).

**Top improvements**
- MUST (evaluation): retake the overview with a camera pose that matches the floor the Lens placed.
- HIGH (Lens, to verify): re-anchor the stage if it ends up outside the view after start.
- MEDIUM (Lens): frame the full torso and the mat's safety line in the kneeling view.
- MEDIUM (evaluation): drive pinches at about 110/min so the gold lock can be captured.
