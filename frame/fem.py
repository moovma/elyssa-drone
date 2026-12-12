"""Small 3D finite element solver on cubic voxels (8-node bricks with incompatible modes).

Units: mm, N, MPa. Used by topopt.py and compare_frames.py.
"""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu

NU = 0.35
CORNERS = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]])


def elasticity():
    lam = NU / ((1 + NU) * (1 - 2 * NU))
    mu = 1 / (2 * (1 + NU))
    d = np.zeros((6, 6))
    d[:3, :3] = lam
    d[np.arange(3), np.arange(3)] += 2 * mu
    d[np.arange(3, 6), np.arange(3, 6)] = mu
    return d


def strain_matrix(grad):
    """grad: (n, 3) shape function gradients -> (6, 3n) strain matrix."""
    b = np.zeros((6, 3 * len(grad)))
    for i, (x, y, z) in enumerate(grad):
        b[:, 3 * i:3 * i + 3] = [[x, 0, 0], [0, y, 0], [0, 0, z], [y, x, 0], [0, z, y], [z, 0, x]]
    return b


def element(h):
    """Stiffness (E = 1) and the stress recovery matrices at the 8 Gauss points."""
    signs = 2 * CORNERS - 1
    pts = [np.array([a, b, c]) / np.sqrt(3) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    d = elasticity()
    kuu, kua, kaa, bs = np.zeros((24, 24)), np.zeros((24, 9)), np.zeros((9, 9)), []
    for p in pts:
        grad = np.array([[s[k] / 8 * np.prod([1 + s[j] * p[j] for j in range(3) if j != k]) for k in range(3)]
                         for s in signs]) * 2 / h
        bu = strain_matrix(grad)
        ba = strain_matrix(np.diag(-2 * p) * 2 / h)      # modes 1 - xi^2, 1 - eta^2, 1 - zeta^2
        weight = (h / 2) ** 3
        kuu += weight * bu.T @ d @ bu
        kua += weight * bu.T @ d @ ba
        kaa += weight * ba.T @ d @ ba
        bs.append((bu, ba))
    condense = np.linalg.solve(kaa, kua.T)
    return kuu - kua @ condense, [d @ (bu - ba @ condense) for bu, ba in bs]


class Mesh:
    def __init__(self, active, h, origin):
        """active: boolean array (nx, ny, nz) of voxels that exist in the model."""
        self.active, self.h, self.origin = active, h, np.asarray(origin, float)
        self.cells = np.argwhere(active)
        nx, ny, nz = active.shape
        nid = lambda p: (p[..., 0] * (ny + 1) + p[..., 1]) * (nz + 1) + p[..., 2]
        full = nid(self.cells[:, None, :] + CORNERS[None, :, :])
        used, local = np.unique(full, return_inverse=True)
        self.nodes = local.reshape(full.shape)
        grid = np.stack(np.unravel_index(used, (nx + 1, ny + 1, nz + 1)), axis=1)
        self.xyz = self.origin + h * grid
        self.edof = (3 * self.nodes[:, :, None] + np.arange(3)).reshape(len(self.cells), 24)
        self.ndof = 3 * len(used)
        self.centres = self.origin + h * (self.cells + 0.5)
        self.ke, self.stress_ops = element(h)
        self.rows = np.repeat(self.edof, 24, axis=1).ravel()
        self.cols = np.tile(self.edof, 24).ravel()

    def solve(self, stiffness, fixed, loads):
        """stiffness: E per element. fixed: boolean per dof. loads: (ndof, ncases)."""
        values = (stiffness[:, None] * self.ke.ravel()[None, :]).ravel()
        k = coo_matrix((values, (self.rows, self.cols)), shape=(self.ndof, self.ndof)).tocsr()
        free = np.flatnonzero(~fixed)
        lu = splu(k[free][:, free].tocsc(), permc_spec="MMD_AT_PLUS_A", diag_pivot_thresh=0.0,
                  options={"SymmetricMode": True})
        u = np.zeros(loads.shape)
        u[free] = lu.solve(loads[free])
        return u

    def von_mises(self, u, e):
        """Largest von Mises stress of each element for one displacement vector."""
        ue = u[self.edof]
        worst = np.zeros(len(self.cells))
        for op in self.stress_ops:
            s = ue @ op.T * e
            normal = 0.5 * ((s[:, 0] - s[:, 1]) ** 2 + (s[:, 1] - s[:, 2]) ** 2 + (s[:, 2] - s[:, 0]) ** 2)
            worst = np.maximum(worst, np.sqrt(normal + 3 * (s[:, 3:] ** 2).sum(axis=1)))
        return worst

    def load(self, select, force, torque=(0, 0, 0)):
        """Spread a force and a torque (about the group's centre) over the selected nodes."""
        nodes = np.flatnonzero(select)
        r = self.xyz[nodes] - self.xyz[nodes].mean(axis=0)
        f = np.tile(np.asarray(force, float) / len(nodes), (len(nodes), 1))
        inertia = sum(np.dot(p, p) * np.eye(3) - np.outer(p, p) for p in r)
        f += np.cross(np.linalg.pinv(inertia) @ np.asarray(torque, float), r)
        out = np.zeros(self.ndof)
        for k in range(3):
            out[3 * nodes + k] = f[:, k]
        return out
