"""
Dataset module for generating synthetic vehicle diagnostic data
"""
import pandas as pd
import numpy as np
from typing import Tuple

# Define vehicle symptoms (50 comprehensive symptoms)
SYMPTOMS = {
    # Engine symptoms (1-10)
    'engine_noise': 'Strange engine noise',
    'rough_idle': 'Rough idle',
    'engine_knocking': 'Engine knocking or pinging',
    'overheating': 'Engine overheating',
    'smoke_engine': 'Smoke from engine',
    'poor_acceleration': 'Poor acceleration',
    'backfire': 'Engine backfire',
    'loss_power': 'Loss of power',
    'fuel_smell': 'Fuel smell',
    'white_exhaust': 'White exhaust smoke',
    
    # Brake symptoms (11-18)
    'brake_noise': 'Brake noise or squeaking',
    'brake_grinding': 'Brake grinding noise',
    'soft_brake': 'Soft or spongy brake pedal',
    'hard_brake': 'Hard brake pedal',
    'brake_vibration': 'Brake vibration or pulsation',
    'brake_fade': 'Brake fade (reduced braking)',
    'brake_fluid_leak': 'Brake fluid leak',
    'pulling_brake': 'Car pulls to one side when braking',
    
    # Transmission symptoms (19-25)
    'transmission_issues': 'Transmission issues',
    'transmission_noise': 'Transmission noise or grinding',
    'transmission_slip': 'Transmission slipping',
    'gear_delay': 'Delay in gear engagement',
    'trans_fluid_leak': 'Transmission fluid leak',
    'difficulty_shifting': 'Difficulty shifting gears',
    'burning_smell_trans': 'Burning smell from transmission',
    
    # Fuel system symptoms (26-30)
    'fuel_efficiency': 'Reduced fuel efficiency',
    'fuel_injector_clog': 'Fuel injector clogging',
    'hesitation': 'Hesitation when accelerating',
    'surging': 'Engine surging or hesitation',
    'fuel_pump_noise': 'Fuel pump noise',
    
    # Electrical symptoms (31-37)
    'electrical_issues': 'Electrical issues',
    'battery_drain': 'Battery draining quickly',
    'alternator_noise': 'Alternator noise or whining',
    'starting_difficulty': 'Difficulty starting engine',
    'flickering_lights': 'Flickering dashboard lights',
    'dead_battery': 'Dead battery',
    'warning_lights': 'Check engine or warning lights',
    
    # Cooling system symptoms (38-41)
    'coolant_leak': 'Coolant leaks',
    'thermostat_issue': 'Inconsistent temperature gauge',
    'fan_noise': 'Fan noise or not working',
    'steam_engine': 'Steam coming from engine',
    
    # Suspension/Steering symptoms (42-47)
    'vibration': 'Vibrations during driving',
    'steering_noise': 'Steering noise or grinding',
    'steering_stiff': 'Stiff steering wheel',
    'steering_loose': 'Loose or wandering steering',
    'clunking_noise': 'Clunking noise from suspension',
    'suspension_bounce': 'Excessive bouncing after bumps',
    
    # Other symptoms (48-50)
    'exhaust_noise': 'Loud exhaust noise',
    'oil_leak': 'Oil leaks',
    'burning_smell': 'Burning smell from vehicle'
}

# Define car faults (target classes)
FAULTS = {
    0: 'Spark Plug Degradation',
    1: 'Engine Timing Issue',
    2: 'Brake Pad Wear',
    3: 'Brake Fluid Leak',
    4: 'Fuel Injector Clog',
    5: 'Cylinder Misfire',
    6: 'Transmission Fluid Low',
    7: 'Cooling System Failure',
    8: 'Alternator Failure',
    9: 'Suspension Problem'
}

def create_synthetic_dataset(n_samples: int = 500, random_state: int = 42) -> Tuple[pd.DataFrame, pd.Series]:
    """
    Generate a synthetic dataset of vehicle symptoms and corresponding faults.
    
    Args:
        n_samples: Number of samples to generate
        random_state: Random seed for reproducibility
        
    Returns:
        Tuple of (features DataFrame, target Series)
    """
    np.random.seed(random_state)
    
    # Create a balanced dataset with samples per fault class
    samples_per_fault = n_samples // 10  # 10 fault classes
    targets = []
    symptom_features = []
    
    for fault_class in range(10):
        for _ in range(samples_per_fault):
            # Generate symptom pattern based on fault type
            sample = generate_symptoms_from_fault(fault_class)
            symptom_features.append(sample)
            targets.append(fault_class)
    
    symptom_features = np.array(symptom_features)
    targets = np.array(targets)
    
    # Shuffle the data
    shuffle_idx = np.random.permutation(len(targets))
    symptom_features = symptom_features[shuffle_idx]
    targets = targets[shuffle_idx]
    
    # Create DataFrame with symptom names as columns
    df_features = pd.DataFrame(
        symptom_features,
        columns=list(SYMPTOMS.keys())
    )
    
    df_targets = pd.Series(targets, name='fault')
    
    return df_features, df_targets

def generate_symptoms_from_fault(fault_class: int) -> np.ndarray:
    """
    Generate realistic symptoms for a specific fault class.
    
    Args:
        fault_class: Fault class (0-9)
        
    Returns:
        Binary array of symptoms
    """
    symptom_list = list(SYMPTOMS.keys())
    n_symptoms = len(symptom_list)
    symptoms = np.zeros(n_symptoms)
    
    # Define symptom patterns for each fault (expanded with more symptoms)
    fault_patterns = {
        0: ['engine_noise', 'rough_idle', 'engine_knocking'],  # Spark Plug Degradation
        1: ['poor_acceleration', 'fuel_efficiency', 'engine_knocking', 'backfire'],  # Engine Timing Issue
        2: ['brake_noise', 'brake_grinding', 'brake_vibration', 'hard_brake'],  # Brake Pad Wear
        3: ['brake_noise', 'soft_brake', 'hard_brake', 'brake_fluid_leak', 'pulling_brake'],  # Brake Fluid Leak
        4: ['poor_acceleration', 'smoke_engine', 'fuel_efficiency', 'hesitation', 'surging'],  # Fuel Injector Clog
        5: ['engine_noise', 'smoke_engine', 'vibration', 'backfire', 'loss_power'],  # Cylinder Misfire
        6: ['transmission_issues', 'transmission_noise', 'difficulty_shifting', 'vibration', 'burning_smell_trans'],  # Transmission Fluid Low
        7: ['overheating', 'coolant_leak', 'steam_engine', 'white_exhaust', 'fan_noise'],  # Cooling System Failure
        8: ['electrical_issues', 'alternator_noise', 'battery_drain', 'flickering_lights', 'starting_difficulty'],  # Alternator Failure
        9: ['vibration', 'clunking_noise', 'suspension_bounce', 'steering_loose'],  # Suspension Problem
    }
    
    # Set primary symptoms
    primary_symptoms = fault_patterns.get(fault_class, [])
    for symptom in primary_symptoms:
        if symptom in symptom_list:
            idx = symptom_list.index(symptom)
            symptoms[idx] = 1
    
    # Add some random secondary symptoms (low noise to keep classes separable)
    for i in range(n_symptoms):
        if symptoms[i] == 0 and np.random.random() < 0.05:
            symptoms[i] = 1
    
    return symptoms

def load_dataset(filepath: str) -> Tuple[pd.DataFrame, pd.Series]:
    """
    Load dataset from CSV file.
    
    Args:
        filepath: Path to the CSV file
        
    Returns:
        Tuple of (features DataFrame, target Series)
    """
    df = pd.read_csv(filepath)
    targets = df['fault']
    features = df.drop('fault', axis=1)
    return features, targets

def save_dataset(features: pd.DataFrame, targets: pd.Series, filepath: str) -> None:
    """
    Save dataset to CSV file.
    
    Args:
        features: Features DataFrame
        targets: Target Series
        filepath: Path to save the CSV file
    """
    df = pd.concat([features, targets], axis=1)
    df.to_csv(filepath, index=False)
    print(f"Dataset saved to {filepath}")

def get_symptom_names() -> list:
    """Get list of symptom names."""
    return list(SYMPTOMS.keys())

def get_fault_names() -> dict:
    """Get dictionary of fault classes and their names."""
    return FAULTS.copy()
