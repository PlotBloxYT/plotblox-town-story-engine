# look.py - measure frames against the Snx measured look (day_warm targets from snx-style/reference/style_measurements.json)
import sys, numpy as np
from PIL import Image
for f in sys.argv[1:]:
    a = np.asarray(Image.open(f).convert("RGB")).astype(float) / 255
    l = a @ [0.2126, 0.7152, 0.0722]
    mx, mn = a.max(2), a.min(2); sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    hi = l > np.percentile(l, 80); lo = l < np.percentile(l, 20)
    warm = lambda m: (a[..., 0][m] - a[..., 2][m]).mean()
    print("%-28s luma %.3f contrast %.3f sat %.3f black %.3f white %.3f shadow_warm %+.3f high_warm %+.3f" % (
        f[-24:], l.mean(), l.std(), sat.mean(), np.percentile(l, 2), np.percentile(l, 98), warm(lo), warm(hi)))
print("TARGET day_warm              luma 0.421 contrast 0.225 sat 0.539 black 0.038 white 0.855 shadow_warm +0.061 high_warm +0.163")
