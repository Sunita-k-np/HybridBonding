# Hybrid Bonding Yield Simulator

A small Python model of how wafer misalignment affects chip yield in
wafer-to-wafer Cu-Cu hybrid bonding.

**Question:** if two wafers are slightly shifted, rotated or stretched when
they are bonded, how many chips still connect properly?

![Yield vs pitch](yield_vs_pitch.png)

![Wafer map](wafer_map.png)

## Method

1. Give each simulated wafer pair a random shift, rotation and expansion error.
2. Calculate the worst misalignment in each chip. It is always at a corner,
   because misalignment varies linearly across the chip.
3. Pass the chip if every pad keeps at least 50% of its contact area.
4. Repeat for 5,000 wafer pairs and average.

## Result

With the assumed inputs, yield is about 98% at 600 nm pitch, 82% at 400 nm and
35% at 200 nm. Chips near the wafer edge do worse, because rotation and
expansion errors grow with distance from the center.

## Run

```
pip install -r requirements.txt
python bonding_yield.py
python -m pytest
```

One test checks the simulation against an exact result: with shift error only,
yield = 1 - exp(-s^2 / 2 sigma^2).

## Inputs (illustrative assumptions, not measured data)

| Input | Value |
|---|---|
| Wafer diameter / chip size | 300 mm / 10 mm |
| Shift, 1 sigma per axis | 40 nm |
| Rotation, 1 sigma | 0.15 microradian |
| Expansion, 1 sigma | 0.15 ppm |
| Pad diameter | half the pitch |

## Limitations

- Alignment errors only: no particles, copper recess, roughness or wafer bow.
- Circular pads of equal size on both wafers.
- Does not check for shorts or leakage to neighboring pads.
- The 50% overlap rule is a simple assumption, not an industry standard.

For a much more complete model, see YAP+ by Z. Chen and P. Gupta (UCLA):
https://arxiv.org/abs/2511.05506
