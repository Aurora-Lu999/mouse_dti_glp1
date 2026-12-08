# Labels in b0 space on the mean b0 (the space of the tractography figure): coronal slices through the hypothalamus and hippocampus labels.
# usage: chk_b0.py b0.nii.gz label.nii.gz outdir     (label ids 59 and 225 = hypothalamus, 51 and 217 = hippocampus; both files with positive strides)
import sys, os, numpy as np, nibabel as nib
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
bf, lf, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
B = nib.load(bf); L = nib.load(lf)
print('b0 shape', B.shape, 'voxel mm', np.round(B.header.get_zooms()[:3], 4), 'diag', np.round(np.diag(B.affine)[:3], 3))
print('label shape', L.shape, 'voxel mm', np.round(L.header.get_zooms()[:3], 4), 'diag', np.round(np.diag(L.affine)[:3], 3))
if B.shape != L.shape or not np.allclose(B.affine, L.affine, atol=1e-3): sys.exit('STOP: b0 and label are not on the same grid; tell Claude the two lines above')
A = B.affine; b = np.asarray(B.dataobj).astype(float); l = np.rint(np.asarray(L.dataobj)).astype(int)
cols = {'hypothalamus 59/225': ([59, 225], 'orange'), 'hippocampus 51/217': ([51, 217], 'cyan')}
ks = []
for n, (ids, c) in cols.items():
    p = np.argwhere(np.isin(l, ids)); print(n, 'voxels', len(p), 'centroid voxel', np.round(p.mean(0), 1)); ks.append(int(round(p.mean(0)[2])))
def view(a):                                               # same display orientation as the T2 figure (dorsal up)
    a = a.T
    if A[1, 1] > 0: a = a[::-1, :]
    if A[0, 0] > 0: a = a[:, ::-1]
    return a
fig, ax = plt.subplots(1, len(sorted(set(ks))), figsize=(7 * len(sorted(set(ks))), 6), squeeze=False)
for a, k in zip(ax[0], sorted(set(ks))):
    s = view(b[:, :, k]); lo, hi = np.percentile(s, [1, 99.5]); a.imshow(s, cmap='gray', vmin=lo, vmax=hi, origin='lower', aspect=B.header.get_zooms()[1] / B.header.get_zooms()[0])
    lab = view(l[:, :, k]); a.contour((lab > 0).astype(float), levels=[0.5], colors='yellow', linewidths=0.3)
    for n, (ids, c) in cols.items():
        m = np.isin(lab, ids).astype(float)
        if m.any(): a.contour(m, levels=[0.5], colors=c, linewidths=1.6)
    a.set_title('b0, coronal k=%d (orange: hypothalamus, cyan: hippocampus, yellow: all labels)' % k, fontsize=9); a.axis('off')
plt.tight_layout(); plt.savefig(out + '/chk_b0_coronal.png', dpi=110); print('wrote', out + '/chk_b0_coronal.png')
