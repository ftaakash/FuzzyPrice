import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import time
from typing import Dict, List, Tuple


class FuzzyPriceEngine:
    """Fuzzy Inference System for dynamic pricing in food delivery"""
    
    def __init__(self):
        # Define input variables
        self.demand = ctrl.Antecedent(np.arange(0, 101, 1), 'demand')
        self.weather = ctrl.Antecedent(np.arange(0, 11, 1), 'weather')
        self.drivers = ctrl.Antecedent(np.arange(0, 101, 1), 'drivers')
        self.distance = ctrl.Antecedent(np.arange(0, 26, 1), 'distance')
        
        # Define output variable
        self.modifier = ctrl.Consequent(np.arange(0.8, 2.51, 0.01), 'modifier')
        
        # Define membership functions for demand (0-100%)
        self.demand['LOW'] = fuzz.trapmf(self.demand.universe, [0, 0, 25, 40])
        self.demand['MEDIUM'] = fuzz.trimf(self.demand.universe, [30, 50, 70])
        self.demand['HIGH'] = fuzz.trapmf(self.demand.universe, [60, 75, 100, 100])
        
        # Define membership functions for weather severity (0-10)
        self.weather['CLEAR'] = fuzz.trapmf(self.weather.universe, [0, 0, 2, 4])
        self.weather['MODERATE'] = fuzz.trimf(self.weather.universe, [3, 5, 7])
        self.weather['BAD'] = fuzz.trapmf(self.weather.universe, [6, 8, 10, 10])
        
        # Define membership functions for driver availability (0-100%)
        self.drivers['SCARCE'] = fuzz.trapmf(self.drivers.universe, [0, 0, 20, 35])
        self.drivers['MODERATE'] = fuzz.trimf(self.drivers.universe, [25, 50, 75])
        self.drivers['AMPLE'] = fuzz.trapmf(self.drivers.universe, [65, 80, 100, 100])
        
        # Define membership functions for distance (0-25 km)
        self.distance['NEAR'] = fuzz.trapmf(self.distance.universe, [0, 0, 3, 6])
        self.distance['MID'] = fuzz.trimf(self.distance.universe, [5, 10, 15])
        self.distance['FAR'] = fuzz.trapmf(self.distance.universe, [12, 18, 25, 25])
        
        # Define membership functions for price modifier output
        self.modifier['DISCOUNT'] = fuzz.trapmf(self.modifier.universe, [0.8, 0.8, 0.9, 1.0])
        self.modifier['NORMAL'] = fuzz.trimf(self.modifier.universe, [0.95, 1.15, 1.35])
        self.modifier['MEDIUM_HIGH'] = fuzz.trimf(self.modifier.universe, [1.25, 1.45, 1.65])
        self.modifier['HIGH'] = fuzz.trimf(self.modifier.universe, [1.55, 1.8, 2.05])
        self.modifier['VERY_HIGH'] = fuzz.trapmf(self.modifier.universe, [1.95, 2.2, 2.5, 2.5])
        
        # Define the 28 Mamdani rules
        self.rules = self._create_rules()
        
        # Create control system
        self.control_system = ctrl.ControlSystem(self.rules)
        self.simulation = ctrl.ControlSystemSimulation(self.control_system)
    
    def _create_rules(self) -> List[ctrl.Rule]:
        """Create the 28 Mamdani IF-THEN rules for pricing logic"""
        rules = []
        
        # Rule 1-3: Low demand scenarios
        rules.append(ctrl.Rule(
            self.demand['LOW'] & self.weather['CLEAR'] & self.drivers['AMPLE'],
            self.modifier['DISCOUNT']
        ))
        rules.append(ctrl.Rule(
            self.demand['LOW'] & self.weather['CLEAR'] & self.drivers['MODERATE'],
            self.modifier['DISCOUNT']
        ))
        rules.append(ctrl.Rule(
            self.demand['LOW'] & self.drivers['AMPLE'],
            self.modifier['DISCOUNT']
        ))
        
        # Rule 4-7: Low demand but challenging conditions
        rules.append(ctrl.Rule(
            self.demand['LOW'] & self.weather['BAD'] & self.drivers['SCARCE'],
            self.modifier['NORMAL']
        ))
        rules.append(ctrl.Rule(
            self.demand['LOW'] & self.weather['MODERATE'] & self.drivers['SCARCE'],
            self.modifier['NORMAL']
        ))
        rules.append(ctrl.Rule(
            self.demand['LOW'] & self.distance['FAR'] & self.drivers['SCARCE'],
            self.modifier['MEDIUM_HIGH']
        ))
        rules.append(ctrl.Rule(
            self.demand['LOW'] & self.weather['BAD'] & self.distance['FAR'],
            self.modifier['MEDIUM_HIGH']
        ))
        
        # Rule 8-12: Medium demand scenarios
        rules.append(ctrl.Rule(
            self.demand['MEDIUM'] & self.weather['CLEAR'] & self.drivers['AMPLE'],
            self.modifier['NORMAL']
        ))
        rules.append(ctrl.Rule(
            self.demand['MEDIUM'] & self.weather['CLEAR'] & self.drivers['MODERATE'],
            self.modifier['NORMAL']
        ))
        rules.append(ctrl.Rule(
            self.demand['MEDIUM'] & self.drivers['MODERATE'] & self.distance['NEAR'],
            self.modifier['NORMAL']
        ))
        rules.append(ctrl.Rule(
            self.demand['MEDIUM'] & self.weather['MODERATE'] & self.drivers['MODERATE'],
            self.modifier['MEDIUM_HIGH']
        ))
        rules.append(ctrl.Rule(
            self.demand['MEDIUM'] & self.drivers['SCARCE'],
            self.modifier['MEDIUM_HIGH']
        ))
        
        # Rule 13-16: Medium demand with challenging conditions
        rules.append(ctrl.Rule(
            self.demand['MEDIUM'] & self.weather['BAD'] & self.drivers['SCARCE'],
            self.modifier['HIGH']
        ))
        rules.append(ctrl.Rule(
            self.demand['MEDIUM'] & self.weather['BAD'] & self.distance['FAR'],
            self.modifier['HIGH']
        ))
        rules.append(ctrl.Rule(
            self.demand['MEDIUM'] & self.distance['FAR'] & self.drivers['SCARCE'],
            self.modifier['HIGH']
        ))
        rules.append(ctrl.Rule(
            self.demand['MEDIUM'] & self.weather['BAD'] & self.drivers['MODERATE'] & self.distance['FAR'],
            self.modifier['VERY_HIGH']
        ))
        
        # Rule 17-20: High demand scenarios
        rules.append(ctrl.Rule(
            self.demand['HIGH'] & self.weather['CLEAR'] & self.drivers['AMPLE'],
            self.modifier['NORMAL']
        ))
        rules.append(ctrl.Rule(
            self.demand['HIGH'] & self.weather['CLEAR'] & self.drivers['MODERATE'],
            self.modifier['MEDIUM_HIGH']
        ))
        rules.append(ctrl.Rule(
            self.demand['HIGH'] & self.drivers['MODERATE'] & self.distance['NEAR'],
            self.modifier['MEDIUM_HIGH']
        ))
        rules.append(ctrl.Rule(
            self.demand['HIGH'] & self.drivers['SCARCE'],
            self.modifier['HIGH']
        ))
        
        # Rule 21-24: High demand with moderate challenges
        rules.append(ctrl.Rule(
            self.demand['HIGH'] & self.weather['MODERATE'] & self.drivers['MODERATE'],
            self.modifier['HIGH']
        ))
        rules.append(ctrl.Rule(
            self.demand['HIGH'] & self.weather['BAD'] & self.drivers['AMPLE'],
            self.modifier['HIGH']
        ))
        rules.append(ctrl.Rule(
            self.demand['HIGH'] & self.distance['FAR'] & self.drivers['MODERATE'],
            self.modifier['HIGH']
        ))
        rules.append(ctrl.Rule(
            self.demand['HIGH'] & self.weather['MODERATE'] & self.distance['MID'],
            self.modifier['HIGH']
        ))
        
        # Rule 25-28: Extreme conditions - Very High surge
        rules.append(ctrl.Rule(
            self.demand['HIGH'] & self.weather['BAD'] & self.drivers['SCARCE'],
            self.modifier['VERY_HIGH']
        ))
        rules.append(ctrl.Rule(
            self.demand['HIGH'] & self.weather['BAD'] & self.distance['FAR'],
            self.modifier['VERY_HIGH']
        ))
        rules.append(ctrl.Rule(
            self.demand['HIGH'] & self.distance['FAR'] & self.drivers['SCARCE'],
            self.modifier['VERY_HIGH']
        ))
        rules.append(ctrl.Rule(
            self.demand['HIGH'] & self.weather['BAD'] & self.drivers['MODERATE'] & self.distance['FAR'],
            self.modifier['VERY_HIGH']
        ))
        
        return rules
    
    def calculate_price(
        self,
        demand_level: float,
        weather_severity: float,
        driver_availability: float,
        distance_km: float,
        base_fee: float = 5.0
    ) -> Dict:
        """Calculate dynamic price using fuzzy inference
        
        Includes fallback to safe default (1.0x modifier) on any error
        """
        start_time = time.time()
        
        try:
            # Set inputs
            self.simulation.input['demand'] = demand_level
            self.simulation.input['weather'] = weather_severity
            self.simulation.input['drivers'] = driver_availability
            self.simulation.input['distance'] = distance_km
            
            # Compute the result
            self.simulation.compute()
            
            # Get the crisp output
            price_modifier = self.simulation.output['modifier']
            final_fee = base_fee * price_modifier
            
            # Calculate inference time
            inference_ms = (time.time() - start_time) * 1000
            
            # Get membership values for explanation
            membership_values = self._get_membership_values(
                demand_level, weather_severity, driver_availability, distance_km
            )
            
            # Determine driver bonus flag
            driver_bonus = self._check_driver_bonus(membership_values, price_modifier)
            
            # Generate explanation
            explanation = self._generate_explanation(
                membership_values, price_modifier, driver_bonus
            )
            
            # Get fired rules
            rules_fired = self._get_fired_rules(membership_values)
            
            return {
                'modifier': round(price_modifier, 2),
                'final_fee': round(final_fee, 2),
                'driver_bonus': driver_bonus,
                'explanation': explanation,
                'rules_fired': rules_fired,
                'inference_ms': round(inference_ms, 2),
                'membership_values': membership_values,
                'fallback_used': False
            }
        
        except Exception as e:
            # Fallback to safe default on any error
            inference_ms = (time.time() - start_time) * 1000
            return {
                'modifier': 1.0,
                'final_fee': base_fee,
                'driver_bonus': False,
                'explanation': 'Using default pricing due to calculation error. Normal base fee applied.',
                'rules_fired': [],
                'inference_ms': round(inference_ms, 2),
                'membership_values': {},
                'fallback_used': True,
                'error': str(e)
            }
    
    def _get_membership_values(
        self, demand: float, weather: float, drivers: float, distance: float
    ) -> Dict:
        """Get membership degree for each fuzzy set"""
        return {
            'demand': {
                'LOW': float(fuzz.interp_membership(self.demand.universe, self.demand['LOW'].mf, demand)),
                'MEDIUM': float(fuzz.interp_membership(self.demand.universe, self.demand['MEDIUM'].mf, demand)),
                'HIGH': float(fuzz.interp_membership(self.demand.universe, self.demand['HIGH'].mf, demand))
            },
            'weather': {
                'CLEAR': float(fuzz.interp_membership(self.weather.universe, self.weather['CLEAR'].mf, weather)),
                'MODERATE': float(fuzz.interp_membership(self.weather.universe, self.weather['MODERATE'].mf, weather)),
                'BAD': float(fuzz.interp_membership(self.weather.universe, self.weather['BAD'].mf, weather))
            },
            'drivers': {
                'SCARCE': float(fuzz.interp_membership(self.drivers.universe, self.drivers['SCARCE'].mf, drivers)),
                'MODERATE': float(fuzz.interp_membership(self.drivers.universe, self.drivers['MODERATE'].mf, drivers)),
                'AMPLE': float(fuzz.interp_membership(self.drivers.universe, self.drivers['AMPLE'].mf, drivers))
            },
            'distance': {
                'NEAR': float(fuzz.interp_membership(self.distance.universe, self.distance['NEAR'].mf, distance)),
                'MID': float(fuzz.interp_membership(self.distance.universe, self.distance['MID'].mf, distance)),
                'FAR': float(fuzz.interp_membership(self.distance.universe, self.distance['FAR'].mf, distance))
            }
        }
    
    def _check_driver_bonus(self, membership_values: Dict, modifier: float) -> bool:
        """Check if driver bonus should be awarded (μ > 0.6 on HIGH/VERY_HIGH)"""
        # Get membership in HIGH and VERY_HIGH output sets
        high_membership = fuzz.interp_membership(
            self.modifier.universe, self.modifier['HIGH'].mf, modifier
        )
        very_high_membership = fuzz.interp_membership(
            self.modifier.universe, self.modifier['VERY_HIGH'].mf, modifier
        )
        
        return bool(high_membership > 0.6 or very_high_membership > 0.6)
    
    def _generate_explanation(self, membership_values: Dict, modifier: float, driver_bonus: bool) -> str:
        """Generate human-readable explanation for the pricing"""
        # Determine dominant fuzzy sets
        demand_term = max(membership_values['demand'].items(), key=lambda x: x[1])[0]
        weather_term = max(membership_values['weather'].items(), key=lambda x: x[1])[0]
        drivers_term = max(membership_values['drivers'].items(), key=lambda x: x[1])[0]
        distance_term = max(membership_values['distance'].items(), key=lambda x: x[1])[0]
        
        # Build explanation
        if modifier < 1.0:
            explanation = f"Price reduced due to {demand_term.lower()} demand and {drivers_term.lower()} driver availability."
        elif modifier < 1.3:
            explanation = f"Normal pricing with {demand_term.lower()} demand, {weather_term.lower()} weather, and {drivers_term.lower()} drivers."
        elif modifier < 1.6:
            explanation = f"Moderate surge due to {demand_term.lower()} demand and {drivers_term.lower()} driver availability."
        elif modifier < 2.0:
            explanation = f"High surge due to {demand_term.lower()} demand, {weather_term.lower()} weather, and {drivers_term.lower()} drivers over {distance_term.lower()} distance."
        else:
            explanation = f"Very high surge due to extreme conditions: {demand_term.lower()} demand, {weather_term.lower()} weather, {drivers_term.lower()} drivers, and {distance_term.lower()} distance."
        
        if driver_bonus:
            explanation += " Driver bonus activated for this delivery."
        
        return explanation
    
    def _get_fired_rules(self, membership_values: Dict) -> List[Dict]:
        """Get list of fired rules with their activation strengths"""
        fired_rules = []
        
        # Sample some key rules and their activation (simplified for MVP)
        demand = membership_values['demand']
        weather = membership_values['weather']
        drivers = membership_values['drivers']
        
        # Check a few representative rules
        if demand['LOW'] > 0 and drivers['AMPLE'] > 0:
            fired_rules.append({
                'rule': 'Low Demand + Ample Drivers → Discount',
                'strength': round(min(demand['LOW'], drivers['AMPLE']), 3)
            })
        
        if demand['MEDIUM'] > 0 and drivers['MODERATE'] > 0:
            fired_rules.append({
                'rule': 'Medium Demand + Moderate Drivers → Normal',
                'strength': round(min(demand['MEDIUM'], drivers['MODERATE']), 3)
            })
        
        if demand['HIGH'] > 0 and drivers['SCARCE'] > 0:
            fired_rules.append({
                'rule': 'High Demand + Scarce Drivers → High Surge',
                'strength': round(min(demand['HIGH'], drivers['SCARCE']), 3)
            })
        
        if demand['HIGH'] > 0 and weather['BAD'] > 0 and drivers['SCARCE'] > 0:
            fired_rules.append({
                'rule': 'High Demand + Bad Weather + Scarce Drivers → Very High Surge',
                'strength': round(min(demand['HIGH'], weather['BAD'], drivers['SCARCE']), 3)
            })
        
        if demand['HIGH'] > 0 and weather['BAD'] > 0 and drivers['MODERATE'] > 0:
            fired_rules.append({
                'rule': 'High Demand + Bad Weather + Moderate Drivers → High Surge',
                'strength': round(min(demand['HIGH'], weather['BAD'], drivers['MODERATE']), 3)
            })
        
        if demand['MEDIUM'] > 0 and weather['BAD'] > 0:
            fired_rules.append({
                'rule': 'Medium Demand + Bad Weather → Medium-High Surge',
                'strength': round(min(demand['MEDIUM'], weather['BAD']), 3)
            })
        
        if demand['HIGH'] > 0 and drivers['MODERATE'] > 0:
            fired_rules.append({
                'rule': 'High Demand + Moderate Drivers → Medium Surge',
                'strength': round(min(demand['HIGH'], drivers['MODERATE']), 3)
            })
        
        # Sort by strength descending
        fired_rules.sort(key=lambda x: x['strength'], reverse=True)
        
        return fired_rules[:5]  # Return top 5 fired rules
