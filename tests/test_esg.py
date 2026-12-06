import unittest
from nbrain_mena_esg import compute_ifrs_s2_inventory


class TestMenaEsg(unittest.TestCase):
    def test_uae_and_saudi_ifrs_s2_calculation(self) -> None:
        inv = compute_ifrs_s2_inventory(
            country_code="AE",
            electricity_kwh="100000",
            renewable_irec_kwh="25000",
            fuels={"diesel_liters": "1000"},
            scope3_tco2e="12.5000",
            revenue_millions="10.0",
        )
        self.assertEqual(inv["scope1_tco2e"], "2.6800")
        self.assertEqual(inv["scope2_location_tco2e"], "40.4000")
        self.assertEqual(inv["scope2_market_tco2e"], "30.3000")
        self.assertEqual(inv["total_market_based_tco2e"], "45.4800")
        self.assertEqual(inv["ifrs_s2_intensity_tco2e_per_m"], "4.5480")


if __name__ == "__main__":
    unittest.main()
