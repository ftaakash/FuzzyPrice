"""
Comprehensive test suite for FuzzyPrice inference engine
Tests all 28 Mamdani rules for 100% coverage
"""

import pytest
import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.fuzzy_engine import FuzzyPriceEngine

# Initialize engine once for all tests
engine = FuzzyPriceEngine()


class TestFuzzyRuleCoverage:
    """Test all 28 Mamdani rules with specific scenarios"""
    
    # Rules 1-3: Low demand scenarios
    
    def test_rule_01_low_demand_clear_ample_drivers(self):
        """Rule 1: Low Demand + Clear Weather + Ample Drivers → Discount"""
        result = engine.calculate_price(
            demand_level=20,
            weather_severity=2,
            driver_availability=85,
            distance_km=5
        )
        assert result['modifier'] < 1.0, "Should give discount"
        assert 0.8 <= result['modifier'] <= 1.0
        
    def test_rule_02_low_demand_clear_moderate_drivers(self):
        """Rule 2: Low Demand + Clear Weather + Moderate Drivers → Discount"""
        result = engine.calculate_price(
            demand_level=25,
            weather_severity=3,
            driver_availability=50,
            distance_km=8
        )
        assert result['modifier'] <= 1.1, "Should have low modifier"
        
    def test_rule_03_low_demand_ample_drivers(self):
        """Rule 3: Low Demand + Ample Drivers → Discount"""
        result = engine.calculate_price(
            demand_level=30,
            weather_severity=5,
            driver_availability=80,
            distance_km=10
        )
        assert result['modifier'] <= 1.2, "Should have reduced pricing"
    
    # Rules 4-7: Low demand with challenging conditions
    
    def test_rule_04_low_demand_bad_weather_scarce_drivers(self):
        """Rule 4: Low Demand + Bad Weather + Scarce Drivers → Normal"""
        result = engine.calculate_price(
            demand_level=30,
            weather_severity=9,
            driver_availability=20,
            distance_km=8
        )
        assert 0.95 <= result['modifier'] <= 1.4
        
    def test_rule_05_low_demand_moderate_weather_scarce_drivers(self):
        """Rule 5: Low Demand + Moderate Weather + Scarce Drivers → Normal"""
        result = engine.calculate_price(
            demand_level=25,
            weather_severity=5,
            driver_availability=25,
            distance_km=7
        )
        assert 1.0 <= result['modifier'] <= 1.5
        
    def test_rule_06_low_demand_far_distance_scarce_drivers(self):
        """Rule 6: Low Demand + Far Distance + Scarce Drivers → Medium-High"""
        result = engine.calculate_price(
            demand_level=30,
            weather_severity=4,
            driver_availability=25,
            distance_km=20
        )
        assert result['modifier'] >= 1.2
        
    def test_rule_07_low_demand_bad_weather_far_distance(self):
        """Rule 7: Low Demand + Bad Weather + Far Distance → Medium-High"""
        result = engine.calculate_price(
            demand_level=28,
            weather_severity=8,
            driver_availability=50,
            distance_km=22
        )
        assert result['modifier'] >= 1.2
    
    # Rules 8-12: Medium demand scenarios
    
    def test_rule_08_medium_demand_clear_ample_drivers(self):
        """Rule 8: Medium Demand + Clear Weather + Ample Drivers → Normal"""
        result = engine.calculate_price(
            demand_level=50,
            weather_severity=2,
            driver_availability=80,
            distance_km=8
        )
        assert 0.95 <= result['modifier'] <= 1.35
        
    def test_rule_09_medium_demand_clear_moderate_drivers(self):
        """Rule 9: Medium Demand + Clear Weather + Moderate Drivers → Normal"""
        result = engine.calculate_price(
            demand_level=52,
            weather_severity=3,
            driver_availability=55,
            distance_km=10
        )
        assert 1.0 <= result['modifier'] <= 1.4
        
    def test_rule_10_medium_demand_moderate_drivers_near(self):
        """Rule 10: Medium Demand + Moderate Drivers + Near Distance → Normal"""
        result = engine.calculate_price(
            demand_level=55,
            weather_severity=4,
            driver_availability=50,
            distance_km=5
        )
        assert 1.0 <= result['modifier'] <= 1.5
        
    def test_rule_11_medium_demand_moderate_weather_moderate_drivers(self):
        """Rule 11: Medium Demand + Moderate Weather + Moderate Drivers → Medium-High"""
        result = engine.calculate_price(
            demand_level=50,
            weather_severity=5,
            driver_availability=50,
            distance_km=10
        )
        assert 1.2 <= result['modifier'] <= 1.7
        
    def test_rule_12_medium_demand_scarce_drivers(self):
        """Rule 12: Medium Demand + Scarce Drivers → Medium-High"""
        result = engine.calculate_price(
            demand_level=55,
            weather_severity=4,
            driver_availability=25,
            distance_km=12
        )
        assert result['modifier'] >= 1.3
    
    # Rules 13-16: Medium demand with challenging conditions
    
    def test_rule_13_medium_demand_bad_weather_scarce_drivers(self):
        """Rule 13: Medium Demand + Bad Weather + Scarce Drivers → High"""
        result = engine.calculate_price(
            demand_level=50,
            weather_severity=8,
            driver_availability=20,
            distance_km=10
        )
        assert result['modifier'] >= 1.5
        
    def test_rule_14_medium_demand_bad_weather_far_distance(self):
        """Rule 14: Medium Demand + Bad Weather + Far Distance → High"""
        result = engine.calculate_price(
            demand_level=52,
            weather_severity=9,
            driver_availability=45,
            distance_km=20
        )
        assert result['modifier'] >= 1.6
        
    def test_rule_15_medium_demand_far_distance_scarce_drivers(self):
        """Rule 15: Medium Demand + Far Distance + Scarce Drivers → High"""
        result = engine.calculate_price(
            demand_level=55,
            weather_severity=5,
            driver_availability=25,
            distance_km=22
        )
        assert result['modifier'] >= 1.6
        
    def test_rule_16_medium_demand_all_challenging(self):
        """Rule 16: Medium Demand + Bad Weather + Moderate Drivers + Far → Very High"""
        result = engine.calculate_price(
            demand_level=50,
            weather_severity=8,
            driver_availability=50,
            distance_km=23
        )
        assert result['modifier'] >= 1.8
    
    # Rules 17-20: High demand scenarios
    
    def test_rule_17_high_demand_clear_ample_drivers(self):
        """Rule 17: High Demand + Clear Weather + Ample Drivers → Normal"""
        result = engine.calculate_price(
            demand_level=75,
            weather_severity=2,
            driver_availability=85,
            distance_km=8
        )
        assert 1.0 <= result['modifier'] <= 1.5
        
    def test_rule_18_high_demand_clear_moderate_drivers(self):
        """Rule 18: High Demand + Clear Weather + Moderate Drivers → Medium-High"""
        result = engine.calculate_price(
            demand_level=78,
            weather_severity=3,
            driver_availability=50,
            distance_km=10
        )
        assert 1.3 <= result['modifier'] <= 1.8
        
    def test_rule_19_high_demand_moderate_drivers_near(self):
        """Rule 19: High Demand + Moderate Drivers + Near Distance → Medium-High"""
        result = engine.calculate_price(
            demand_level=80,
            weather_severity=4,
            driver_availability=55,
            distance_km=5
        )
        assert 1.2 <= result['modifier'] <= 1.7
        
    def test_rule_20_high_demand_scarce_drivers(self):
        """Rule 20: High Demand + Scarce Drivers → High"""
        result = engine.calculate_price(
            demand_level=85,
            weather_severity=4,
            driver_availability=20,
            distance_km=10
        )
        assert result['modifier'] >= 1.7
    
    # Rules 21-24: High demand with moderate challenges
    
    def test_rule_21_high_demand_moderate_weather_moderate_drivers(self):
        """Rule 21: High Demand + Moderate Weather + Moderate Drivers → High"""
        result = engine.calculate_price(
            demand_level=80,
            weather_severity=6,
            driver_availability=50,
            distance_km=12
        )
        assert result['modifier'] >= 1.6
        
    def test_rule_22_high_demand_bad_weather_ample_drivers(self):
        """Rule 22: High Demand + Bad Weather + Ample Drivers → High"""
        result = engine.calculate_price(
            demand_level=82,
            weather_severity=8,
            driver_availability=80,
            distance_km=10
        )
        assert result['modifier'] >= 1.5
        
    def test_rule_23_high_demand_far_distance_moderate_drivers(self):
        """Rule 23: High Demand + Far Distance + Moderate Drivers → High"""
        result = engine.calculate_price(
            demand_level=85,
            weather_severity=4,
            driver_availability=50,
            distance_km=20
        )
        assert result['modifier'] >= 1.7
        
    def test_rule_24_high_demand_moderate_weather_mid_distance(self):
        """Rule 24: High Demand + Moderate Weather + Mid Distance → High"""
        result = engine.calculate_price(
            demand_level=80,
            weather_severity=6,
            driver_availability=55,
            distance_km=12
        )
        assert result['modifier'] >= 1.5
    
    # Rules 25-28: Extreme conditions - Very High surge
    
    def test_rule_25_high_demand_bad_weather_scarce_drivers(self):
        """Rule 25: High Demand + Bad Weather + Scarce Drivers → Very High"""
        result = engine.calculate_price(
            demand_level=85,
            weather_severity=9,
            driver_availability=20,
            distance_km=12
        )
        assert result['modifier'] >= 2.0
        assert result['driver_bonus'] == True, "Driver bonus should be activated"
        
    def test_rule_26_high_demand_bad_weather_far_distance(self):
        """Rule 26: High Demand + Bad Weather + Far Distance → Very High"""
        result = engine.calculate_price(
            demand_level=82,
            weather_severity=8,
            driver_availability=45,
            distance_km=22
        )
        assert result['modifier'] >= 1.9
        
    def test_rule_27_high_demand_far_distance_scarce_drivers(self):
        """Rule 27: High Demand + Far Distance + Scarce Drivers → Very High"""
        result = engine.calculate_price(
            demand_level=88,
            weather_severity=5,
            driver_availability=18,
            distance_km=24
        )
        assert result['modifier'] >= 2.0
        assert result['driver_bonus'] == True
        
    def test_rule_28_extreme_conditions_all_factors(self):
        """Rule 28: High Demand + Bad Weather + Moderate Drivers + Far → Very High"""
        result = engine.calculate_price(
            demand_level=85,
            weather_severity=9,
            driver_availability=50,
            distance_km=24
        )
        assert result['modifier'] >= 2.0


class TestPerformance:
    """Test inference performance"""
    
    def test_inference_latency_under_10ms(self):
        """Ensure inference completes in under 10ms"""
        result = engine.calculate_price(
            demand_level=75,
            weather_severity=8,
            driver_availability=25,
            distance_km=15
        )
        assert result['inference_ms'] < 10, f"Inference took {result['inference_ms']}ms, should be <10ms"
        
    def test_batch_scenarios_performance(self):
        """Test performance with multiple calculations"""
        import time
        start = time.time()
        for i in range(100):
            engine.calculate_price(
                demand_level=50 + i % 50,
                weather_severity=i % 10,
                driver_availability=30 + i % 60,
                distance_km=5 + i % 20
            )
        elapsed = (time.time() - start) * 1000
        avg_per_calc = elapsed / 100
        assert avg_per_calc < 10, f"Average calculation took {avg_per_calc}ms"


class TestOutputValidation:
    """Test output constraints and validation"""
    
    def test_modifier_within_bounds(self):
        """Ensure modifier stays within 0.8x - 2.5x range"""
        # Test extreme low conditions
        result_low = engine.calculate_price(0, 0, 100, 1)
        assert 0.8 <= result_low['modifier'] <= 2.5
        
        # Test extreme high conditions
        result_high = engine.calculate_price(100, 10, 0, 25)
        assert 0.8 <= result_high['modifier'] <= 2.5
        
    def test_explanation_exists(self):
        """Ensure explanation is always generated"""
        result = engine.calculate_price(60, 6, 40, 12)
        assert result['explanation'] is not None
        assert len(result['explanation']) > 0
        assert isinstance(result['explanation'], str)
        
    def test_rules_fired_list(self):
        """Ensure rules fired are returned"""
        result = engine.calculate_price(70, 7, 35, 15)
        assert 'rules_fired' in result
        assert isinstance(result['rules_fired'], list)
        assert len(result['rules_fired']) > 0
        
    def test_driver_bonus_flag(self):
        """Test driver bonus activation"""
        # High surge scenario should activate bonus
        result_high = engine.calculate_price(90, 9, 15, 23)
        assert result_high['driver_bonus'] == True
        
        # Normal scenario should not activate bonus
        result_normal = engine.calculate_price(40, 3, 70, 8)
        assert result_normal['driver_bonus'] == False


class TestEdgeCases:
    """Test boundary conditions"""
    
    def test_minimum_values(self):
        """Test with all minimum input values"""
        result = engine.calculate_price(0, 0, 0, 0, base_fee=1.0)
        assert result['modifier'] > 0
        assert result['final_fee'] > 0
        
    def test_maximum_values(self):
        """Test with all maximum input values"""
        result = engine.calculate_price(100, 10, 100, 25, base_fee=20.0)
        assert result['modifier'] > 0
        assert result['final_fee'] > 0
        
    def test_boundary_demand_levels(self):
        """Test demand boundaries between fuzzy sets"""
        # Test at LOW/MEDIUM boundary (around 30-40%)
        result = engine.calculate_price(35, 5, 50, 10)
        assert result['modifier'] > 0
        
        # Test at MEDIUM/HIGH boundary (around 60-70%)
        result = engine.calculate_price(65, 5, 50, 10)
        assert result['modifier'] > 0


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
