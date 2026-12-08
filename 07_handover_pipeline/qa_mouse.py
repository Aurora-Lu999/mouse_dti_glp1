# Automatic QA for one mouse. usage: qa_mouse.py <mouse> <outdir>. Prints PASS / WARN / INFO lines and saves qa_colourFA.png.
# Thresholds marked (guess) are not validated; look at the picture and the numbers, not only at the flags.
import sys, re, os, numpy as np, nibabel as nib
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
m, O = sys.argv[1:3]
def flag(ok, msg): print(('PASS ' if ok else 'WARN ') + msg)
L = nib.load(O+'/label.nii.gz'); A = L.affine; lab = np.rint(L.get_fdata()).astype(int)
mask = nib.load(O+'/mask.nii.gz').get_fdata() > 0; fa = nib.load(O+'/fa.nii.gz').get_fdata(); v1 = nib.load(O+'/v1.nii.gz').get_fdata()
# registration
cov = ((lab > 0) & mask).sum() / max(mask.sum(), 1)
flag(cov >= 0.80, 'label coverage of the mask %.3f (our mice 0.85-0.97; a wrong registration gave 0.28-0.77)' % cov)
M = np.loadtxt(O+'/T2_to_b0.mat') if os.path.exists(O+'/T2_to_b0.mat') else None
if M is not None: d = np.diag(M)[:3]; flag(bool(np.all(np.abs(d) > 0.9)), 'FLIRT matrix diagonal %.3f %.3f %.3f (about 1 expected; a rotation shows as small or negative values)' % tuple(d))
ids = np.unique(lab[(lab > 0) & mask]); flag(len(ids) >= 320, '%d of 332 labels have voxels in the mask (our mice 323-331)' % len(ids))
# head orientation from the labels (assumes a correct registration)
pos = lambda mk: (A[:3,:3] @ np.argwhere(mk).T).T + A[:3,3]
c = lambda vals: pos(np.isin(lab, vals)).mean(0)
try:
    u = c([287,180,181,247,257]) - c([121,14,15,81,91]); e = u/np.linalg.norm(u)
    dv = 1 if c([125,291,111,277])[1] > c([14,15,180,181,81,247])[1] else -1
    ax = 'xyz'[int(np.argmax(np.abs(e)))]
    flag(ax == 'x' and abs(e).max() > 0.95 and dv == 1, 'head orientation from labels: left-right along %s (|e|=%.2f), +y %s (all our 57 mice: x, ventral)' % (ax, abs(e).max(), 'ventral' if dv == 1 else 'dorsal'))
except Exception as ex: flag(False, 'head orientation could not be computed (%s)' % ex)
# tensor
mf = fa[mask]; flag((mf == 0).mean() < 0.10, 'share of mask voxels with FA == 0: %.3f (our mice < 0.08 in labels)' % (mf == 0).mean())
print('INFO mean FA in mask %.3f, share of mask voxels with FA > 0.2: %.2f (tensor-fit mask; our 23 GLP-1 mice 0.61-0.90, 34 controls 0.59-0.85)' % (mf.mean(), (mf > 0.2).mean()))
# principal direction share along image j
sel = mask & (fa > 0.2); jshare = (np.argmax(np.abs(v1[sel]), axis=1) == 1).mean() if sel.any() else float('nan')
print('INFO share of voxels (FA > 0.2) with principal direction along image j: %.2f (our mice 0.24-0.79; high values go with a bluish colour FA)' % jshare)
# tractography and connectome
ml = float(open(O+'/meanlen.txt').read().split()[0]); print('INFO mean streamline length %.2f mm (with the y flip we got 3.6-4.5 mm cohort means; unflipped about 3.5 mm)' % ml)
rows = [[float(x) for x in re.split(r'[,\s]+', l.strip()) if x] for l in open(O+'/count.csv') if l.strip()]
C = np.zeros((332, 332)); k = min(332, len(rows)); C[:k,:k] = np.array(rows)[:k,:k]
tot = np.triu(C, 1).sum(); homo = sum(C[i,i+166] for i in range(166)); inter = C[:166,166:].sum()
print('INFO connectome: %d streamlines assigned, homotopic share %.2f %%, interhemispheric share %.1f %% (shift + y flip: GLP-1 3.4, controls 3.6; 18-19 %%)' % (tot, 100*homo/tot, 100*inter/tot))
# colour FA picture: three coronal slices (axis k), i and j reversed as in our figures, channels [0,2,1]
col = np.clip(np.abs(v1)[..., [0,2,1]] * (fa*2.5)[..., None], 0, 1); kk = np.argwhere(mask)[:,2]; ks = np.quantile(kk, [0.3, 0.5, 0.7]).astype(int)
fig, ax = plt.subplots(1, 3, figsize=(12, 4))
for a, kq in zip(ax, ks): a.imshow(col[::-1, ::-1, kq].transpose(1, 0, 2), origin='lower'); a.set_title('%s slice k=%d' % (m, kq), fontsize=9); a.axis('off')
plt.tight_layout(); plt.savefig(O+'/qa_colourFA.png', dpi=110)
