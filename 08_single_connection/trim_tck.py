# Display-only trimming of ROI-targeted streamlines: keep each streamline from its first point inside the seed label to its end in the target label.
# usage: trim_tck.py in.tck seed.nii.gz target.nii.gz out.tck [N_first]   (masks with positive strides, same space as the tck; N_first = keep only the first N streamlines)
import sys, numpy as np, nibabel as nib
from nibabel.streamlines import Tractogram, TckFile
inf, sf, tf, outf = sys.argv[1:5]; nfirst = int(sys.argv[5]) if len(sys.argv) > 5 else None
S = nib.load(sf); T = nib.load(tf)
if S.shape != T.shape or not np.allclose(S.affine, T.affine, atol=1e-3): sys.exit('STOP: seed and target masks are not on the same grid')
sm = np.asarray(S.dataobj) > 0; tm = np.asarray(T.dataobj) > 0; inv = np.linalg.inv(S.affine)
def inside(mask, pts):
    v = np.rint(pts @ inv[:3, :3].T + inv[:3, 3]).astype(int); ok = np.all((v >= 0) & (v < np.array(mask.shape)), axis=1)
    r = np.zeros(len(pts), bool); r[ok] = mask[v[ok, 0], v[ok, 1], v[ok, 2]]; return r
def trim(pts):
    a = inside(tm, pts[[0, -1]])
    if a[0] and not a[1]: pts = pts[::-1]                  # orient so that the streamline ends in the target
    elif not a[1]: return None, 'no end in target'
    s = np.flatnonzero(inside(sm, pts))
    if len(s) == 0: return None, 'never in seed'
    return pts[s[0]:], 'ok'
def length(p): return float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum())
tck = nib.streamlines.load(inf); sls = list(tck.streamlines)[:nfirst] if nfirst else list(tck.streamlines)
kept, why, l0, l1 = [], {}, [], []
for p in sls:
    q, w = trim(np.asarray(p, float)); why[w] = why.get(w, 0) + 1
    if q is not None: kept.append(q.astype(np.float32)); l0.append(length(np.asarray(p, float))); l1.append(length(q))
print('input streamlines', len(sls), 'kept', len(kept), 'reasons', why)
print('mean length before %.2f mm, after %.2f mm' % (np.mean(l0), np.mean(l1)))
TckFile(Tractogram(kept, affine_to_rasmm=np.eye(4)), header=tck.header).save(outf); print('wrote', outf)
