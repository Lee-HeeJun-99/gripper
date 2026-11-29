# P1 current-source spatial whole-cable contrast (cycle112)

This is a product-specific extension of the existing scipy free/contact/free BVP,
not a new general simulator or a finished-rope material certification. The actual
candidate references the seated22 spool, floor radius 11.00 mm and nominal cable
radius .25 mm. The centerline obstacle is R=11.25 mm. Source producer/BOM and
actual cylindrical STEP face/radial classification are archived in
`validation/integrated/primaryP1_flooridentity112a`.

The first cycle112 radius10.93/11.18 experiments inherited a wrong checkpoint
premise. Preserve them as source-inapplicable contrasts; their intersections do
not justify cutting or changing the current spool.

## Conditional constitutive and boundary model

Use the original conditional cable mass per finished material length. EI is the
same 193 GPa / 49 equal (.5/9) mm wire contrast, not a source 7x7 bound. The rod
is inextensible, isotropic in bending, without modeled twist or finite axial EA.
Finished rope EA/EI/fill, swage, fatigue, pressure, friction and source material
allowables remain unknown. No hardware or motor rating follows from this model.

Both actual nipple locations and tangents are boundary conditions; their
returned force/moment requires real termination capacity. The drum departure
is a free boundary. No tangent clamp or point couple is inserted there.
Contact is one connected, frictionless cylindrical arc, with nonnegative radial
distributed and edge-point normal reactions. Edge tangential forces must vanish.
This topology and point-reaction contrast does not certify compliant contact,
uniqueness/stability, full finite groove/pocket compatibility or global energy.

## Spatial contact equations

Let e_r=(cos(theta),0,sin(theta)), e_c=(sin(theta),0,-cos(theta)) and e_y=(0,1,0).
The ordered basis (e_r,e_c,e_y) is right handed. With arc-length s, pitch b and
k=db/ds, the constrained centerline has

- theta'=-cos(b)/R, y'=sin(b)
- t=cos(b)e_c+sin(b)e_y
- M=EI[k e_r-sin(b)cos(b)^2/R e_c+cos(b)^3/R e_y]

From M'+t cross n=0, with n=n_r e_r+n_c e_c+n_y e_y:

- n_r=-3 EI cos(b)sin(b)k/R
- k'=(sin(b)n_c-cos(b)n_y)/EI-sin(b)cos(b)^3/R^2

From n'+w+q e_r=0, with the original world gravity w=(0,0,-mu*g):

- n_c'=-n_r cos(b)/R+w_z cos(theta)
- n_y'=0
- q=n_c cos(b)/R-n_r'-w_z sin(theta)
- n_r'=-3 EI[(cos(b)^2-sin(b)^2)k^2+cos(b)sin(b)k']/R

The two free spans use the existing spherical-tangent bending equations with
actual XYZ positions, constant-gravity internal force n(s)=n(0)-w*s and exact
unit tangents. At each free/contact boundary, position and both tangent angles
match. Free angular momenta match p_a=-EI cos(b)^3/R and p_b=EI*k. Both tangential
internal force components match. Normal force jumps are retained and checked
nonnegative; no jump in bending moment or hidden edge tangential support.

The unknowns include both free lengths, contact length and actual rotor angle.
The full finished material length is fixed. A prescribed terminal traction is a
conditional demand port; the coupled existing rod solve then imposes actual
rotor command. It is not a hardware current/speed/cutoff calibration.

## Verification and limits

BVP residual, boundary residual, total length, nonpenetration, pressure and edge
normal signs, edge tangential residual and complete XYZ force/moment integrals
are recorded. Independent whole-cable cuts include both free spans, distributed
and edge floor reactions, gravity and both nipple force/moments. The flat-floor
centerline axial condition |y|<.20 mm is only a sufficient .25 mm tube envelope
inside the source .90 mm flat; actual finite groove/pockets still need CAD audit.

This replaces the planar zero-lateral-force omission that allowed the preceding
coupled contrast to settle by -.24689007858 mm and violate its actual end face.
No axial DOF is hidden or fixed to rescue that branch. The spatial model must
settle the same physical radial and end-face inequalities.

A whole-cable local identity, converged conditional rod/carrier equations, a
valid solid, or an exit code0 does not qualify the22 system gates, source rope,
full3D Finger/Frame/fixture, mesh1%/time.1%, history/global energy, Stage1 or final
same-revision3-Finger release. Stage3 remains prohibited.
