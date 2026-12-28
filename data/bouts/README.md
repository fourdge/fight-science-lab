# Observed bout records

One file per real bout: `data/bouts/<bout_id>.yaml`. The ids wanted are listed in
`matchups/<slug>/validation.yaml`. Fighter baselines are computed from these rows, and the punch and
knockdown rates are then adjusted for opponents.

```yaml
schema_version: "0.3.0"
bout_id: "<same as the file name>"
boxers: ["<boxer>", "<opponent>"]     # boxer ids as used in validation.yaml
result:
  winner: "<boxer id>"                # null for a draw
  method: "decision"                  # decision | stoppage
  ending_round: 12
  source_url: "https://..."
punch_rounds:                         # every round, both boxers
  - {round: 1, boxer: "<id>", thrown: , landed: , power_thrown: , power_landed: ,
     body_landed: , knockdowns_scored: 0, source_url: "https://..."}
score_rounds:                         # every scored round, all 3 judges
  - {round: 1, judge: "<name>", points: {"<boxer>": , "<opponent>": },
     source_url: "https://..."}
```

Rules:
- Copy numbers only from a source you have opened. Never from memory or a model.
- BoxRec refuses automated reading. Its judges' cards count only once a person has read the page and it is
  marked in `data/read_by_hand.yaml`. Never copy a round-by-round punch table from it.
- A table is complete or absent. If punch data cannot be found, leave out `punch_rounds`
  and set `punch_data_unavailable:` to what you searched and where. The held-out test then uses the
  whole-fight totals in `data/punch_totals.yaml`, if they give thrown and landed for both men.
- A stoppage is scored only for the rounds before `ending_round`.
- The boxers and the last round must match the fight's entry in `data/punch_totals.yaml`, which says how
  long it lasted to the second.
- CompuBox tables are third-party records. Check reuse rights before committing them
  to a public repository (see `DATA_LICENSE.md`).

Check the derived baselines with `make derive`. A baseline may only say
`status: "verified"` when it matches the value derived from these rows.
