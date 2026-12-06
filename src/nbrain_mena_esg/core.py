"""Exact Decimal GHG Protocol Scope 1 & 2 + IFRS S2 carbon engine for 8 MENA national grids."""
from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from typing import Any

# Harmonized national grid operating/combined margin factors (kg CO2e per kWh)
MENA_GRID_KG_CO2E_PER_KWH: dict[str, str] = {
    "SA": "0.568",  # Saudi Arabia (SEC / DNA)
    "AE": "0.404",  # UAE (DEWA / EWEC grid average under Climate Law 11/2024)
    "EG": "0.456",  # Egypt (EEHC / FRA Decree 108)
    "JO": "0.438",  # Jordan (NEPCO)
    "OM": "0.512",  # Oman (Nama)
    "BH": "0.545",  # Bahrain (EWA)
    "KW": "0.618",  # Kuwait (MEW)
    "QA": "0.489",  # Qatar (Kahramaa)
}

# IPCC AR6 stationary/mobile fuel factors (kg CO2e per unit)
FUEL_KG_CO2E: dict[str, str] = {
    "diesel_liters": "2.68",
    "gasoline_liters": "2.31",
    "natural_gas_m3": "2.02",
    "lpg_kg": "2.98",
}

Q4 = Decimal("0.0001")


def _q4(v: Decimal) -> Decimal:
    return v.quantize(Q4, rounding=ROUND_HALF_UP)


def compute_ifrs_s2_inventory(
    *,
    country_code: str,
    electricity_kwh: str | int | Decimal,
    renewable_irec_kwh: str | int | Decimal = "0",
    fuels: dict[str, str | int | Decimal] | None = None,
    scope3_tco2e: str | int | Decimal = "0",
    revenue_millions: str | int | Decimal | None = None,
) -> dict[str, Any]:
    cc = country_code.upper()
    if cc not in MENA_GRID_KG_CO2E_PER_KWH:
        raise ValueError(f"Unsupported MENA grid country {country_code}")
    grid_ef = Decimal(MENA_GRID_KG_CO2E_PER_KWH[cc])
    kwh = Decimal(str(electricity_kwh))
    irec = min(kwh, max(Decimal("0"), Decimal(str(renewable_irec_kwh))))

    scope1_kg = Decimal("0")
    for fname, qty in (fuels or {}).items():
        if fname not in FUEL_KG_CO2E:
            raise ValueError(f"Unsupported fuel key {fname}")
        scope1_kg += Decimal(str(qty)) * Decimal(FUEL_KG_CO2E[fname])

    scope1_t = _q4(scope1_kg / Decimal("1000"))
    scope2_loc_t = _q4((kwh * grid_ef) / Decimal("1000"))
    scope2_mkt_t = _q4(((kwh - irec) * grid_ef) / Decimal("1000"))
    scope3_t = _q4(Decimal(str(scope3_tco2e)))
    total_mkt_t = _q4(scope1_t + scope2_mkt_t + scope3_t)

    intensity = None
    if revenue_millions is not None and Decimal(str(revenue_millions)) > 0:
        intensity = format(_q4(total_mkt_t / Decimal(str(revenue_millions))), "f")

    return {
        "country_code": cc,
        "grid_ef_kg_per_kwh": format(grid_ef, "f"),
        "scope1_tco2e": format(scope1_t, "f"),
        "scope2_location_tco2e": format(scope2_loc_t, "f"),
        "scope2_market_tco2e": format(scope2_mkt_t, "f"),
        "scope3_tco2e": format(scope3_t, "f"),
        "total_market_based_tco2e": format(total_mkt_t, "f"),
        "ifrs_s2_intensity_tco2e_per_m": intensity,
    }
