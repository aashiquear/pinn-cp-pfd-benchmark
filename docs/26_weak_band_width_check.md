# 26. Apparent fracture energy of a weak band against its width (case B2)

Made 2026-12-14 with PINNACLE branch `feat/twin-boundary-fracture` (working tree of Phase 60
on 44b5a40; the case uses parts that have not changed since Phase 51: `pfd_evolution`,
`pfd_steady`, function `interface_band`). Case B2 of
`docs/17_twin_boundary_fracture_research_plan.md` §8. Row `twin-B2-band-width` of
`docs/run_ledger.md`; command in `docs/reproduce_twin.md`.

**Tier (PROJECT_GUIDELINES §5): 2**, agreement with an independent closed form (sharp band)
and with an independent numerical solution of the same boundary-value problem (smooth band).
The plan named (hansendorr 2019 interface) as the target at tier 3. That paper was read as
metadata and index summary only (`bib/references.bib`, note of the entry), so its numbers are
`unavailable` and nothing here is compared with it.

## 1. Question

The plates of cases B1, B7a and B7b give the twin boundaries 0.25 of the bulk fracture
energy in a smooth band 5 µm wide, which is the damage length l0 of those decks. The damage
profile of a crack is wider than that band: it reaches into the bulk on both sides, so a
crack that runs along the boundary pays more than 0.25 of the bulk fracture energy. By how
much, for which width and profile of the band, and which multiplier has to be written in a
deck to obtain a wanted apparent value?

## 2. Set-up

A crack at rest in the middle of the band, in the direction normal to it (one dimension).
The damage is held at 1 on the crack plane and nothing drives it elsewhere, so the field is
the minimizer of the AT2 surface functional with a fracture energy that varies across the
crack, Gc(x) = Gc s(x):

    G_app = 2 ∫₀^∞ Gc s(x) [ d² / (2 l0) + (l0 / 2) d'² ] dx,   d(0) = 1.

G_app is the surface energy per unit crack area; for s = 1 it equals Gc with the profile
exp(−x/l0). The deck solves the half x ≥ 0 on a line of 80 µm (16 l0).

| quantity | value | provenance |
|---|---|---|
| Gc (bulk), l0 | 1.2 MPa µm, 5 µm | as in `decks/twin/B1_mg_twin_lamella_plate.i` (`assumed`, `reported_table` there) |
| multiplier r in the band | 0.25 and 0.5 | 0.25 as in B1 (`reported_table` for grain boundaries in (hu 2026 microcrack), `assumed` for a twin boundary); 0.5 `assumed`, second point of the series |
| width w of the band | 0.25, 0.5, 1, 2, 4, 8 times l0 | variable of the series |
| profile | sharp (box of width w) and smooth (s = 1 − (1 − r) exp(−π (x/w)²)) | the two profiles of `interface_band`; both integrate to w |
| mesh | "fine": 640 linear elements, h = l0/40, one Gauss point; "plate": 32 linear elements, h = l0/2, two Gauss points | the second one is the resolution of the plates of B1 and B7 |

Deck: `decks/twin/B2_weak_band_width.i` (the case sharp, w = l0, r = 0.25, fine mesh);
`scripts/twin_b2_check.py` writes one copy per case, runs it and integrates G_app from the
nodal field with the shape functions of the run and the function `interface_band` itself.
48 runs, NumPy, float64, 0.8 to 4.4 s each (94 s in all) on the workstation.

References:

- **Sharp band, closed form** (`derived`). Inside the band d = cosh(x/l0) + B sinh(x/l0),
  outside it d decays as exp(−x/l0); d and the flux s d' are continuous at x = w/2. With
  a = w / (2 l0): B = −(cosh a + r sinh a) / (sinh a + r cosh a), and since the energy of a
  solution equals the flux at the crack, G_app / Gc = −r B:

      G_app / Gc = r (1 + r tanh a) / (r + tanh a).

  It is 1 for w → 0 and r for w ≫ l0.
- **Both profiles, finite-volume solution** (`derived`): the same equation on 40,000 cells,
  written in the script and independent of PINNACLE. Against the closed form of the sharp
  band it is within 0.03 %.

## 3. Result

Apparent fracture energy over the bulk value, G_app / Gc (fine mesh; the reference is the
finite-volume solution, for the sharp band the closed form gives the same digits):

| w / l0 | sharp, r = 0.25 | smooth, r = 0.25 | sharp, r = 0.5 | smooth, r = 0.5 |
|---|---|---|---|---|
| 0.25 | 0.689 | 0.761 | 0.851 | 0.870 |
| 0.5 | 0.536 | 0.626 | 0.753 | 0.785 |
| 1 | 0.392 | 0.483 | 0.640 | 0.683 |
| 2 | 0.294 | 0.367 | 0.547 | 0.592 |
| 4 | 0.256 | 0.297 | 0.506 | 0.536 |
| 8 | 0.250 | 0.265 | 0.500 | 0.511 |

- PINNACLE on the fine mesh agrees with the closed form of the sharp band within 0.003 % and
  with the finite-volume solution within 0.10 % in all 24 cases (largest for the narrowest
  smooth band).
- **The band of the plates B1 and B7 (smooth, w = l0, r = 0.25) has an apparent fracture
  energy of 0.48 of the bulk, not 0.25.** A sharp band of the same width gives 0.39. The
  written multiplier is reached within 3 % only from w = 4 l0 (sharp) and is still 6 % off at
  w = 8 l0 for the smooth profile, whose tails reach further.
- On the plate mesh (h = l0/2, linear elements) the value is higher still where the band
  is not resolved: 0.527 for the band of B1 and B7 (+9.0 % against the resolved value),
  +13 % and +16 % for the smooth bands of 0.25 and 0.5 l0 and +20 % and +33 % for the
  sharp ones, which are narrower than an element; +3.6 % for the smooth band of 2 l0, and
  0.6 to 1.0 % for the sharp bands from w = l0, whose edges are on element boundaries (the
  bulk alone is 1.0 % high on that mesh). For r = 0.5 the smooth band of width l0 is
  3.1 % high.

**Correction of 2026-12-14 (later the same day).** The first version of this document
called the plate mesh "quadratic" and gave 0.501 (+3.7 %) for the band of B1 and B7 and
+12 % for the sharp band of width l0. PINNACLE has linear elements only; `order` of a
variable is the number of Gauss points per direction (one or two on a line, always 2 × 2
on a quadrilateral). The runs were right and are unchanged; the script had integrated
their nodal values with a parabola through every three nodes. It now uses the linear
shape functions of the run, and the numbers above are the result. The values of the fine
mesh (the table above) and the multipliers below do not change: at h = l0/40 the two
evaluations agree to five digits, and the multipliers come from the finite-volume
solution.

Multiplier to write in a deck for a wanted apparent ratio (inverted from the finite-volume
solution, `derived`; `results/twin/B2_multiplier.csv`):

| w / l0 | sharp, wanted 0.25 | smooth, wanted 0.25 | sharp, wanted 0.5 | smooth, wanted 0.5 |
|---|---|---|---|---|
| 0.25 | 0.041 | 0.005 | 0.121 | 0.041 |
| 0.5 | 0.080 | 0.019 | 0.222 | 0.126 |
| 1 | 0.142 | 0.061 | 0.350 | 0.269 |
| 2 | 0.209 | 0.137 | 0.451 | 0.394 |
| 4 | 0.245 | 0.202 | 0.494 | 0.462 |
| 8 | 0.250 | 0.234 | 0.500 | 0.489 |

Figure: `figures/twin/B2_weak_band_width.png` (apparent fracture energy against width with
the closed form; crack profiles; the multiplier to write).

## 4. What follows for the other cases

- The damage values reported for B1, B7a and B7b are those of the decks as written and are
  not changed by this note: those checks compare with closed forms that use the same band.
  What changes is the reading of the number 0.25 in them: it is the multiplier at the center
  of the band, and the boundary those plates represent is about half as tough as the bulk
  (0.48 resolved, 0.53 on their mesh) for a crack at rest on it; for a crack that runs
  along it see `docs/31`.
- A deck that should represent a boundary with a given fraction of the bulk fracture energy
  takes its multiplier from the second table: 0.061 for a smooth band of width l0 and a
  wanted ratio of 0.25. Such a small multiplier lowers the local fracture energy at the
  center of the band by a factor of 16, which moves the onset of damage there to a much
  lower load; whether onset or propagation is to be matched has to be decided per case.

## 5. Limits

- The number is the surface energy of a crack at rest that lies in the middle of the band
  and is straight. It is the limit a propagating crack approaches; no propagation run was
  made (a pre-cracked strip pulled until the crack runs along the band would measure the
  same quantity from the load, and would add the effect of the mesh in the direction of
  propagation).
- One dimension: the band is aligned with the mesh. The lamella of B1 and B7 is inclined to
  the mesh lines, which this check does not cover.
- AT2 model without a driving energy in the bulk. In a loaded plate the damage of the AT2
  model is not zero away from the crack, which changes the profile and the energy; the
  values above are for the crack alone.
- No comparison with (hansendorr 2019 interface), whose values were not available.
