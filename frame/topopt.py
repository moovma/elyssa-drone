"""3D topology optimization (SIMP, optimality criteria) of one quarter of the frame.

Free to use: everything around the battery bay and along the arm, 0 to 9 mm high.
Fixed shape: motor holder, battery bay and pin headers (empty), board screw points.
Run: python topopt.py [volume fraction]      result: topopt_result.npz, topopt.png
"""
import sys
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.ndimage import convolve

from fem import Mesh

H = 1.0
NX, NY, NZ = 59, 59, 9
MOTOR = np.array([52.0, 52.0])
SCREWS = [np.array([18.2, 32.0]), np.array([13.1, 32.0])]   # carrier screw, Elyssa post
D = (MOTOR - [17.7, 32.5]) / np.linalg.norm(MOTOR - [17.7, 32.5])
HOLDER_R, BORE_R = 5.7, 4.2


def plan_distance(x, y, a, b):
    ab = b - a
    t = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1]) / ab.dot(ab), 0, 1)
    return np.hypot(x - a[0] - t * ab[0], y - a[1] - t * ab[1])


def domain():
    i, j, k = np.meshgrid(np.arange(NX), np.arange(NY), np.arange(NZ), indexing="ij")
    x, y, z = (i + 0.5) * H, (j + 0.5) * H, (k + 0.5) * H
    r = np.hypot(x - MOTOR[0], y - MOTOR[1])
    centre = (x < 20) & (y < 35)
    corridor = plan_distance(x, y, np.array([12.0, 28.0]), MOTOR) < 8
    active = (centre | corridor | (r < HOLDER_R)) & ~((x < 13) & (y < 25.5)) & ~(r < BORE_R)
    # pin headers of Elyssa (keep clear, except at the post)
    active &= ~((x > 12.8) & (x < 16.2) & (y < 32.5) & (np.hypot(x - 13.1, y - 32) > 2.4))
    solid = (r >= BORE_R) & (r < HOLDER_R)
    for s in SCREWS:
        d = np.hypot(x - s[0], y - s[1])
        solid |= (d < 2.4) & (d >= 0.9) & (z < 6)
        active &= ~(d < 0.9)
    solid |= (r < BORE_R) & (z < 1)
    active |= solid
    return active, solid & active


def boundary(mesh):
    x, y, z = mesh.xyz.T
    fixed = np.zeros(mesh.ndof, bool)
    for s in SCREWS:                                    # boards clamped to the frame here
        near = np.flatnonzero((np.hypot(x - s[0], y - s[1]) < 2.5) & (z < 0.1))
        for k in range(3):
            fixed[3 * near + k] = True
    fixed[3 * np.flatnonzero(x < 0.1)] = True           # symmetry planes
    fixed[3 * np.flatnonzero(y < 0.1) + 1] = True
    return fixed


def load_cases(mesh):
    """Crash and flight loads on the motor holder (N, N.mm)."""
    x, y, z = mesh.xyz.T
    r = np.hypot(x - MOTOR[0], y - MOTOR[1])
    holder = (r < HOLDER_R + 0.3) & (r > BORE_R - 0.3)
    radial, side, up = np.array([*D, 0]), np.array([-D[1], D[0], 0]), np.array([0, 0, 1.0])
    cases = [
        mesh.load(holder, 24 * up, -24 * 4.5 * side),          # landing on the foot, 4.5 mm outward
        mesh.load(holder, 12 * side, -12 * 15 * radial),       # sideways hit at the top of the holder
        mesh.load(holder, -20 * radial + 6 * up),              # head-on hit
        mesh.load(holder, 0.5 * up, 3 * radial),               # full throttle
    ]
    return np.array(cases).T, np.array([1.0, 1.0, 0.5, 0.2])


def optimise(fraction, iterations=60):
    active, solid = domain()
    mesh = Mesh(active, H, (0, 0, 0))
    fixed = boundary(mesh)
    loads, weight = load_cases(mesh)
    cells = tuple(mesh.cells.T)
    keep = solid[cells]
    reach = np.arange(-1, 2)
    gx, gy, gz = np.meshgrid(reach, reach, reach, indexing="ij")
    kernel = np.maximum(0, 1.6 - np.sqrt(gx**2 + gy**2 + gz**2))
    norm = convolve(active.astype(float), kernel, mode="constant")[cells]

    def smooth(values):
        grid = np.zeros(active.shape)
        grid[cells] = values
        return convolve(grid, kernel, mode="constant")[cells]

    x = np.where(keep, 1.0, fraction)
    print(f"{len(mesh.cells)} elements, {mesh.ndof} dofs, volume fraction {fraction}", flush=True)
    for it in range(iterations):
        start = time.time()
        rho = np.where(keep, 1.0, smooth(x) / norm)
        e = 1e-6 + rho**3
        u = mesh.solve(e, fixed, loads)
        energy = np.zeros(len(x))
        compliance = 0.0
        for n in range(loads.shape[1]):
            ue = u[:, n][mesh.edof]
            # each case scaled by its own compliance so that none dominates
            total = float(loads[:, n] @ u[:, n])
            if it == 0 and n == 0:
                scale = np.zeros(loads.shape[1])
            if it == 0:
                scale[n] = weight[n] / total
            energy += scale[n] * np.einsum("ij,jk,ik->i", ue, mesh.ke, ue)
            compliance += scale[n] * total
        sens = smooth(-3 * rho**2 * energy / norm)
        vol = smooth(np.ones(len(x)) / norm)
        lo, hi = 1e-12, 1e6
        while (hi - lo) / (hi + lo) > 1e-4:
            mid = (lo + hi) / 2
            step = np.sqrt(np.maximum(-sens, 0) / (vol * mid))
            new = np.clip(x * step, np.maximum(0, x - 0.2), np.minimum(1, x + 0.2))
            new[keep] = 1
            if np.where(keep, 1.0, smooth(new) / norm).mean() > fraction:
                lo = mid
            else:
                hi = mid
        change = float(np.abs(new - x).max())
        x = new
        if it % 5 == 0 or it == iterations - 1:
            print(f"iteration {it:3d}  compliance {compliance:8.3f}  change {change:.2f}  {time.time() - start:.1f} s", flush=True)
        if change < 0.02:
            break
    density = np.zeros(active.shape)
    density[cells] = np.where(keep, 1.0, smooth(x) / norm)
    return density


def picture(density, path):
    solid = density > 0.4
    fig, axes = plt.subplots(2, 2, figsize=(11, 10))
    axes[0, 0].imshow(density.mean(axis=2).T, origin="lower", cmap="Greys")
    axes[0, 0].set_title("top view (material through the height)")
    axes[0, 1].imshow(solid[:, :, 0].T, origin="lower", cmap="Greys")
    axes[0, 1].set_title("slice at the bottom, z = 0.5")
    axes[1, 0].imshow(solid[:, :, NZ // 2].T, origin="lower", cmap="Greys")
    axes[1, 0].set_title("slice at mid height")
    axes[1, 1].imshow(solid[:, :, -1].T, origin="lower", cmap="Greys")
    axes[1, 1].set_title("slice at the top, z = 8.5")
    fig.tight_layout()
    fig.savefig(path, dpi=90)


if __name__ == "__main__":
    fraction = float(sys.argv[1]) if len(sys.argv) > 1 else 0.22
    result = optimise(fraction)
    np.savez_compressed("topopt_result.npz", density=result)
    picture(result, "topopt.png")
    print("saved topopt_result.npz and topopt.png")
