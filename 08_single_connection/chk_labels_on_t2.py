# Atlas labels on the T2 (no b0 registration involved): coronal slices through the hypothalamus and hippocampus labels.
# usage: chk_t2.py T2.nii.gz labels_native.nii.gz outdir     (label ids 59 and 1059 = hypothalamus, 51 and 1051 = hippocampus)
import sys, os, numpy as np, nibabel as nib
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
t2f, labf, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
T = nib.load(t2f); L = nib.load(labf)
print('T2 shape', T.shape, 'axcodes', nib.aff2axcodes(T.affine), 'voxel mm', np.round(T.header.get_zooms()[:3], 4))
print('label shape', L.shape, 'axcodes', nib.aff2axcodes(L.affine), 'voxel mm', np.round(L.header.get_zooms()[:3], 4))
if T.shape != L.shape or not np.allclose(T.affine, L.affine, atol=1e-3): sys.exit('STOP: T2 and labels are not on the same grid; tell Claude the two lines above')
t = np.asarray(T.dataobj).astype(float); l = np.rint(np.asarray(L.dataobj)).astype(int)
cols = {'hypothalamus 59/1059': ([59, 1059], 'orange'), 'hippocampus 51/1051': ([51, 1051], 'cyan')}
cen = {}
for n, (ids, c) in cols.items():
    p = np.argwhere(np.isin(l, ids)); cen[n] = p.mean(0); print(n, 'voxels', len(p), 'centroid voxel', np.round(p.mean(0), 1), 'k range', p[:, 2].min(), p[:, 2].max())
ks = sorted({int(round(v[2])) for v in cen.values()})
fig, ax = plt.subplots(1, len(ks), figsize=(7 * len(ks), 6), squeeze=False)
for a, k in zip(ax[0], ks):
    s = t[:, :, k].T; lo, hi = np.percentile(s, [1, 99]); a.imshow(s, cmap='gray', vmin=lo, vmax=hi, origin='lower', aspect=T.header.get_zooms()[1] / T.header.get_zooms()[0])
    lab = l[:, :, k].T
    a.contour((lab > 0).astype(float), levels=[0.5], colors='yellow', linewidths=0.3)
    for n, (ids, c) in cols.items():
        m = np.isin(lab, ids).astype(float)
        if m.any(): a.contour(m, levels=[0.5], colors=c, linewidths=1.6)
    a.set_title('coronal slice k=%d  (orange: hypothalamus, cyan: hippocampus, yellow: all labels)' % k, fontsize=9); a.axis('off')
plt.tight_layout(); plt.savefig(out + '/chk_T2_coronal.png', dpi=110); print('wrote', out + '/chk_T2_coronal.png')
