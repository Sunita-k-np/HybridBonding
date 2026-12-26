"""Monte Carlo yield of wafer-to-wafer Cu-Cu hybrid bonding (alignment errors only).

Units: wafer positions in mm, misalignment and pad sizes in nm.
Handy conversion: 1 microradian (or 1 ppm) of error at 1 mm gives 1 nm.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---- Inputs: ILLUSTRATIVE ASSUMPTIONS, not measured data ----
WAFER_RADIUS = 150.0    # mm (300 mm wafer)
CHIP_SIZE = 10.0        # mm (square chip)
SIGMA_SHIFT = 40.0      # nm, random shift in x and in y
SIGMA_ROTATION = 0.15   # microradian
SIGMA_EXPANSION = 0.15  # ppm
MIN_OVERLAP = 0.5       # a pad must keep at least 50% of its contact area
PAD_RATIO = 0.5         # pad diameter / pitch


def overlap_fraction(s, d):
    """Shared area of two circular pads of diameter d, offset by s (0 to 1)."""
    u = np.clip(np.asarray(s) / d, 0, 1)
    return (2 / np.pi) * (np.arccos(u) - u * np.sqrt(1 - u**2))


def allowed_shift(pitch):
    """Largest misalignment (nm) that still keeps MIN_OVERLAP, by bisection."""
    d = PAD_RATIO * pitch
    low, high = 0.0, d
    for _ in range(60):
        mid = (low + high) / 2
        if overlap_fraction(mid, d) > MIN_OVERLAP:
            low = mid
        else:
            high = mid
    return low


def chip_centers():
    """Centers (mm) of the chips that fit completely on the wafer."""
    n = int(WAFER_RADIUS // CHIP_SIZE) + 1
    grid = np.arange(-n, n + 1) * CHIP_SIZE
    x, y = (a.ravel() for a in np.meshgrid(grid, grid))
    h = CHIP_SIZE / 2
    fits = np.hypot(abs(x) + h, abs(y) + h) <= WAFER_RADIUS
    return x[fits], y[fits]


def worst_misalignment(n_wafers=5000, seed=0, sigma_shift=SIGMA_SHIFT,
                       sigma_rotation=SIGMA_ROTATION,
                       sigma_expansion=SIGMA_EXPANSION):
    """Worst misalignment (nm) in every chip; shape (n_wafers, n_chips).

    Misalignment varies linearly across a chip, so its largest value is
    always at a corner. Checking four corners therefore covers every pad.
    """
    rng = np.random.default_rng(seed)
    tx, ty = rng.normal(0, sigma_shift, (2, n_wafers, 1))
    rot = rng.normal(0, sigma_rotation, (n_wafers, 1))
    exp = rng.normal(0, sigma_expansion, (n_wafers, 1))
    x, y = chip_centers()
    h = CHIP_SIZE / 2
    worst = np.zeros((n_wafers, x.size))
    for cx, cy in [(-h, -h), (-h, h), (h, -h), (h, h)]:
        dx = tx - rot * (y + cy) + exp * (x + cx)
        dy = ty + rot * (x + cx) + exp * (y + cy)
        worst = np.maximum(worst, np.hypot(dx, dy))
    return worst


def plot_yield_vs_pitch(worst, path="yield_vs_pitch.png"):
    pitches = np.linspace(100, 1000, 60)
    y = [100 * np.mean(worst <= allowed_shift(p)) for p in pitches]
    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.plot(pitches, y, color="#2a78d6", lw=2)
    ax.set(xlabel="Pad pitch (nm)", ylabel="Chip yield (%)", ylim=(0, 102),
           title="Simulated yield falls quickly at fine pitch")
    ax.grid(color="#e5e5e5", lw=0.7)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=160)


def plot_wafer_map(worst, pitch=400, path="wafer_map.png"):
    x, y = chip_centers()
    chip_yield = 100 * np.mean(worst <= allowed_shift(pitch), axis=0)
    fig, ax = plt.subplots(figsize=(5.8, 5))
    colors = matplotlib.colors.LinearSegmentedColormap.from_list(
        "blue", ["#cde2fb", "#3987e5", "#0d366b"])
    norm = plt.Normalize(chip_yield.min(), chip_yield.max())
    s = CHIP_SIZE - 0.8
    for cx, cy, v in zip(x, y, chip_yield):
        ax.add_patch(plt.Rectangle((cx - s / 2, cy - s / 2), s, s,
                                   color=colors(norm(v)), lw=0))
    ax.add_patch(plt.Circle((0, 0), WAFER_RADIUS, fill=False, color="#888888"))
    ax.set(xlim=(-155, 155), ylim=(-155, 155), aspect="equal",
           xlabel="x (mm)", ylabel="y (mm)",
           title=f"Simulated chip yield at {pitch} nm pitch")
    fig.colorbar(plt.cm.ScalarMappable(norm, colors), ax=ax, label="Yield (%)")
    fig.tight_layout()
    fig.savefig(path, dpi=160)


if __name__ == "__main__":
    worst = worst_misalignment()
    print("pitch (nm)  allowed shift (nm)  yield (%)")
    for p in (200, 300, 400, 600, 800, 1000):
        s = allowed_shift(p)
        print(f"{p:10d}  {s:18.1f}  {100 * np.mean(worst <= s):9.1f}")
    plot_yield_vs_pitch(worst)
    plot_wafer_map(worst)
