"""Fit report for the assembly: lead clearances and bend radii (cad run check_fit.py)."""

import itertools

import enclosure as enc

asm = enc.assembly().shape


def parts(node, path=""):
    for c in node.children:
        p = f"{path}/{c.label}"
        if c.children:
            yield from parts(c, p)
        else:
            yield p, c


every = dict(parts(asm))
leads = {k: v for k, v in every.items() if "/lead-" in k}
own_joint = {"lead-5v": "joint-5v", "lead-gnd": "joint-gnd"}

print(f"wire OD {enc.WIRE_OD} mm, bend radius (centreline) {enc.BEND_R} mm"
      f" = {enc.BEND_R / enc.WIRE_OD:.1f} x OD")
(a, sa), (b, sb) = leads.items()
print(f"lead to lead: {sa.distance_to(sb):.2f} mm")
for name, lead in leads.items():
    short = name.rsplit("/", 1)[1]
    rows = []
    for other, shape in every.items():
        if other == name or other.endswith(own_joint[short]) or "/lead-" in other:
            continue
        rows.append((lead.distance_to(shape), other))
    rows.sort()
    print(f"{short}: nearest")
    for d, other in rows[:6]:
        print(f"   {d:6.2f} mm  {other}")
