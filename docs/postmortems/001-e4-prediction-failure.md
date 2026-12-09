# Postmortem 001 — E4 prediction hit rate was 0%

## Summary
The first E4 run reported a 0% optimizer prediction hit rate: every accepted edit's stated prediction
failed verification. The optimizer still improved held-out success, but the prediction mechanism looked
broken.

## Impact
The prediction-verification loop — a core contribution claim — appeared not to work. No production
impact (scripted experiment).

## Root cause
The proposer chose the component with the highest weight for the *worst* search family, but predicted
that the *worst family* would improve most. Editing a component improves every family in proportion to
that family's weight for the component; another family often had a higher weight, so it improved more
than the predicted family. The prediction was systematically wrong, not the acceptance/success logic.

## Evidence
`docs/postmortems` triggered by the E4 report listing 15 identical "predicted incident_triage did not
improve most" failures. Root weights for `incident_triage`: tools 0.30 (tied), memory 0.30; the proposer
picked `tools`, whose highest family weight is `vendor_onboarding` (0.40).

## Fix
Changed the scripted proposer to predict `argmax_family(weight[family][component])` — the family most
sensitive to the chosen component. Re-ran E4: prediction hit rate 100%, no failed predictions, held-out
gain unchanged at 0.162. Surfaced the failure in this postmortem rather than only reporting the fixed
run.

## Lesson
A prediction is a claim about the edit's *effect*, not the edit's *intent*. Verify the mechanism on the
first run; keep the failed version documented.
