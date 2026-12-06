import numpy as np, itertools
e19 = np.radians(19.4712206); dirs = [np.array([0, 1., 0])]
for az in range(0, 180, 30): dirs.append(np.array([np.cos(np.radians(az)), 0, np.sin(np.radians(az))]))
for az in (0, 60, 120):
    for s in (1, -1): dirs.append(np.array([np.cos(e19)*np.cos(np.radians(az)), s*np.sin(e19), np.cos(e19)*np.sin(np.radians(az))]))
normals = []
for d1, d2 in itertools.combinations(dirs, 2):
    n = np.cross(d1, d2)
    if np.linalg.norm(n) < 1e-9: continue
    n /= np.linalg.norm(n); n = n if n[np.argmax(np.abs(n) > 1e-9)] > 0 else -n
    if not any(np.allclose(n, m, atol=1e-9) for m in normals): normals.append(n)
