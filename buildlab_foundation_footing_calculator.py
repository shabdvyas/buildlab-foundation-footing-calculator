"""Isolated footing sizing from soil bearing capacity. Stdlib only."""
import math
from dataclasses import dataclass

@dataclass
class Footing:
    required_area_m2: float
    side_m: float
    provided_area_m2: float
    pressure_kpa: float
    concrete_m3: float
    rebar_kg: float
    utilisation: float
    ok: bool

def round_up(value, step=0.05):
    return math.ceil(value / step) * step

def design(column_load_kn, sbc_kpa, depth_m=0.45, self_weight=0.10,
           rebar_kg_per_m3=85.0):
    """sbc = safe bearing capacity of soil in kN/m2 (kPa)."""
    if column_load_kn <= 0 or sbc_kpa <= 0 or depth_m <= 0:
        raise ValueError("load, SBC and depth must be positive")
    total_load = column_load_kn * (1 + self_weight)
    required = total_load / sbc_kpa
    side = round_up(math.sqrt(required))
    provided = side * side
    pressure = total_load / provided
    concrete = provided * depth_m
    return Footing(required, side, provided, pressure, concrete,
                   concrete * rebar_kg_per_m3, pressure / sbc_kpa,
                   pressure <= sbc_kpa)

def pressure_with_moment(load_kn, side_m, moment_knm):
    """Max/min edge pressure for uniaxial moment on a square footing."""
    if load_kn <= 0 or side_m <= 0:
        raise ValueError("load and side must be positive")
    area = side_m ** 2
    section_modulus = side_m ** 3 / 6
    avg = load_kn / area
    bending = moment_knm / section_modulus
    return avg + bending, avg - bending

def soil_hint(sbc_kpa):
    if sbc_kpa < 100:
        return "weak soil - consider raft or pile foundation"
    if sbc_kpa < 180:
        return "medium soil - isolated footings usually work"
    return "good soil - isolated footings economical"

def main():
    print("=== BuildLab Foundation Footing Calculator ===")
    cases = [("Single-storey column", 350, 150),
             ("Two-storey column", 650, 180),
             ("Heavy column, weak soil", 900, 100),
             ("Light column, good soil", 250, 250)]
    for label, load, sbc in cases:
        f = design(load, sbc)
        print(f"\n{label}: load {load} kN, SBC {sbc} kPa ({soil_hint(sbc)})")
        print(f"  Required area {f.required_area_m2:.2f} m2 -> "
              f"footing {f.side_m:.2f} x {f.side_m:.2f} m")
        print(f"  Bearing pressure {f.pressure_kpa:.0f} kPa "
              f"({f.utilisation*100:.0f}% of SBC) {'OK' if f.ok else 'OVER'}")
        print(f"  Concrete {f.concrete_m3:.2f} m3, rebar ~{f.rebar_kg:.0f} kg")
    pmax, pmin = pressure_with_moment(650, 2.0, 60)
    print(f"\nMoment check 650 kN + 60 kNm on 2.0 m footing: "
          f"max {pmax:.0f} kPa, min {pmin:.0f} kPa")
    print("Note: preliminary sizing; structural design must follow code.")

if __name__ == "__main__":
    main()
