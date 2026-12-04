"""Fuel technology metadata and generation classification."""
from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class Fueltech:
    label: str
    group: str | None
    icon: str
    renewable: bool = False
    generation: Literal["fossil", "renewable", "other"] | None = None


FUELTECHS = {
    "battery_charging": Fueltech("Battery (Charging)", "battery_charging", "mdi:battery-charging"),
    "battery_discharging": Fueltech("Battery (Discharging)", "battery_discharging", "mdi:battery-minus"),
    "bioenergy_biogas": Fueltech("Biogas", "bioenergy", "mdi:leaf", True, "renewable"),
    "bioenergy_biomass": Fueltech("Biomass", "bioenergy", "mdi:leaf", True, "renewable"),
    "coal_black": Fueltech("Coal (Black)", "coal", "mdi:factory", generation="fossil"),
    "coal_brown": Fueltech("Coal (Brown)", "coal", "mdi:factory", generation="fossil"),
    "distillate": Fueltech("Distillate", "distillate", "mdi:oil", generation="fossil"),
    "gas_ccgt": Fueltech("Gas (CCGT)", "gas", "mdi:fire", generation="fossil"),
    "gas_ocgt": Fueltech("Gas (OCGT)", "gas", "mdi:fire", generation="fossil"),
    "gas_recip": Fueltech("Gas (Reciprocating)", "gas", "mdi:fire", generation="fossil"),
    "gas_steam": Fueltech("Gas (Steam)", "gas", "mdi:fire", generation="fossil"),
    "gas_wcmg": Fueltech("Gas (Coal Mine Waste)", "gas", "mdi:fire", generation="fossil"),
    "hydro": Fueltech("Hydro", "hydro", "mdi:water", True, "renewable"),
    "pumps": Fueltech("Pumps", "pumps", "mdi:pump"),
    "solar_rooftop": Fueltech("Solar (Rooftop)", "solar", "mdi:solar-panel", True, "renewable"),
    "solar_thermal": Fueltech("Solar (Thermal)", "solar", "mdi:solar-panel", True, "renewable"),
    "solar_utility": Fueltech("Solar (Utility)", "solar", "mdi:solar-panel", True, "renewable"),
    "wind": Fueltech("Wind", "wind", "mdi:wind-turbine", True, "renewable"),
    "wind_offshore": Fueltech("Offshore Wind", "wind", "mdi:wind-turbine", True, "renewable"),
    "aggregator_vpp": Fueltech("Aggregator (VPP)", None, "mdi:power-plug", True),
    "aggregator_dr": Fueltech("Aggregator (DR)", None, "mdi:power-plug", True),
    "nuclear": Fueltech("Nuclear", None, "mdi:atom", generation="other"),
    "imports": Fueltech("Network Import", None, "mdi:arrow-down-bold"),
    "exports": Fueltech("Network Export", None, "mdi:arrow-up-bold"),
    "interconnector": Fueltech("Interconnector", None, "mdi:swap-horizontal"),
    "battery": Fueltech("Battery", None, "mdi:battery"),
}
