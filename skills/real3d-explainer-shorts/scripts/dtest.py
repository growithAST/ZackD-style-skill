"""Dissolve probe: for every frame i, how well is frame i (and i+-2) a linear blend of i-k and i+k?
Prints the best candidates. Usage: dtest.py VIDEO [k]"""
import cv2, numpy as np, sys

def load(path, hp=True):
    cap = cv2.VideoCapture(path); G = []
    while True:
        ok, f = cap.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(f, (90, 160), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32)
        if hp:
            g = g - cv2.GaussianBlur(g, (0, 0), 2)
        G.append(g.ravel())
    return np.stack(G)

def probe(G, k=5):
    n = len(G); out = []
    idx = np.arange(k, n - k)
    A, B = G[idx - k], G[idx + k]; D = A - B
    dn = np.abs(D).mean(1); dd = (D * D).sum(1) + 1e-6
    res = {}
    for off in (-2, 0, 2):
        F = G[idx + off] - B
        al = np.clip((F * D).sum(1) / dd, 0, 1)
        err = np.abs(F - al[:, None] * D).mean(1) / (dn + 1e-6)
        # compare with "nearest endpoint" error: a cut or motion has blend no better than snapping
        snap = np.minimum(np.abs(F).mean(1), np.abs(F - D).mean(1)) / (dn + 1e-6)
        res[off] = (al, err, snap)
    return idx, dn, res

if __name__ == '__main__':
    G = load(sys.argv[1]); k = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    idx, dn, r = probe(G, k)
    al0, e0, s0 = r[0]; alm, em, _ = r[-2]; alp, ep, _ = r[2]
    score = (e0 + em + ep) / 3
    gain = s0 - e0
    ok = (alm > al0) & (al0 > alp) & (al0 > .3) & (al0 < .7) & (dn > 4)
    order = np.argsort(score)
    c = 0
    for j in order:
        if ok[j]:
            print(int(idx[j]), round(float(score[j]), 3), round(float(gain[j]), 3), round(float(dn[j]), 1), round(float(al0[j]), 2))
            c += 1
            if c > 14: break
