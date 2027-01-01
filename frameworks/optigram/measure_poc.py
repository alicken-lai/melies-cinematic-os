# SPDX-License-Identifier: Apache-2.0
"""Measure original calibration render ROIs, using NumPy and Pillow (optional)."""
import json,sys,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from engine.optigram import plan
def measure(path):
    a=np.asarray(Image.open(path).convert('RGB'),dtype=float)/255
    y=a@np.array([.2126,.7152,.0722])
    boxes=[(46,192),(246,392),(446,592)]
    rs=[]
    for x0,x1 in boxes:
        profile=y[125:235,x0:x1].mean(axis=0)
        lo,hi=np.percentile(profile,[10,90])
        rs.append({"contrast_display_luma":round(float((hi-lo)/(hi+lo)),5),
                   "edge_gradient_p95":round(float(np.percentile(np.abs(np.diff(profile)),95)),5)})
    return {"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"resolution":[a.shape[1],a.shape[0]],"near_mid_far":rs}
p=Path(sys.argv[1]);r={x.stem:measure(x) for x in sorted(p.glob('*.png'))}
q=plan(medium='optical',environment='clear',beta_override=.014,distances_m=(2,4,8),focal_mm=45,aperture_f=2.8,focus_m=4)
print(json.dumps({"renderer":"Blender 4.3.2 Cycles CPU, 48 samples, seed 17, no denoising",
 "design":{"beta_m_inv":.014,"focal_mm":45,"f_number":2.8,"focus_m":4,"depth_m":[2,4,8],
 "analytic_transmission":q.transmission,"analytic_coc_mm":q.coc_mm,"analytic_dof_m":q.dof_m},
 "metric_scope":"display-referred luma proxy; mean ROI rows, not physical radiance or human preference; 3 fixed target ROIs",
 "results":r},indent=2))
