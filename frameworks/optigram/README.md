# OPTIGRAM v0.1 — Physical Optical Realism Engine
Project-original design CC BY 4.0; engine and tests Apache-2.0. 2027-01-01, NT$0.

## Scope and ownership
The nine lightweight modules refine existing Module 08-REALISM and Module 18, not a competing camera gate. LUMIGRAM/Module 01 own motivated sources and illumination; MOTIONGRAM owns camera trajectory, orientation and velocity. OPTIGRAM owns propagation, focal response and visual restraint. The existing camera/lens gate is authoritative for shot values, RIG/S0–S5, and semantic translation. Preserve the one timeline, ICP and CAEP including exact scoped story exception, DD-FAST three deliverables, and Audio-First. No additional required shot field, model call, theme or output.

| Module | v0.1 behavior |
|---|---|
| ATMOSPHERE | Scene-dependent medium prior; explicit override, clear allowed |
| SCATTERING | Beer–Lambert direct transmission, simplified homogeneous airlight |
| DEPTH | Ordered distance anchors; distinguish attenuation from defocus |
| FOCUS | Thin-lens circle of confusion and DOF range; infinity represented by null |
| LENS | Lens type retained from M18; aberration/flare only if motivated (design) |
| SURFACE | Original material response and texture retained (design) |
| SENSOR | Exposure, highlight rolloff and motion blur tied to existing decisions (design) |
| PERCEPTION | Deliberate focal saliency; graphic/locked source bypass, justified deep focus |
| REALISM-QA | Flags fog motivation, deliberate deep focus, locked content review; local render inspection |

## Physics and limits
Water vapor is usually invisible. Aerosol droplets and particles scatter light; refraction is distinct. A uniform medium with extinction beta (m^-1) gives direct transmission exp(-beta*d); 1-T is not a universal blur percentage. The airlight approximation I=J*T+A*(1-T) works in linear radiance, not arbitrary display RGB. No Mie particle-size inversion, spectral phase function, humidity estimation or inhomogeneous ray integration. Presets are illustrative priors, not measurements; clear is legitimate. Fog threshold is a guard heuristic.

For focal length f, object distance z, focus distance s (all mm), and f-number N, sensor blur diameter = f²|z-s|/[N*z*(s-f)]. Acceptable CoC defaults to .03 mm as an explicit illustrative viewing assumption; use the appropriate sensor, enlargement and viewing distance. Actual diffraction, aberrations, autofocus, retinal adaptation and display response are not simulated. Deep focus and optical clear air are valid artistic choices. A focal-plane constraint does not modify movement or time.

## Usage
```python
from engine.optigram import plan
p = plan(medium="optical", environment="clean_indoor",
         distances_m=(2,4,8), focal_mm=45, aperture_f=2.8, focus_m=4)
print(p.visual_prompt, p.qa)
```
QA flags are design review requests, not proof of model correctness. Numeric values only guide the director; visual English output must pass existing ICP/CAEP. Temporal focus changes follow the original focus action, not an independent clock. Neither a standalone skill installation nor automated renderer activation.

## Reproduction
```sh
python -m unittest discover -s tests -p test_optigram.py -v
blender -b -t 6 -P frameworks/optigram/render_poc.py -- /absolute/output
python -m engine plan-check --plan tests/fixtures/shot-plan.json
```
Four original calibration images A/B/C/D use a fixed scene of equal projected-size depth targets, fixed light/material/geometry and seed. A=neither, B=volume only, C=DOF only, D=both. D tests the two new physically active factors; other seven module decisions are shared or design-only. Cycles volume scattering is not identical to the analytic airlight approximation. A real AI model, artist-quality footage and human blind preference are intentionally not claimed. No paid APIs.
