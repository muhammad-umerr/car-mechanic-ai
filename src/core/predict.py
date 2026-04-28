"""
Prediction module for diagnosing car faults based on symptoms
"""

import os
import joblib
import pandas as pd
import numpy as np
from src.core.dataset import get_symptom_names, get_fault_names, SYMPTOMS


class FaultDiagnosticSystem:
    """AI-based system for diagnosing car faults."""

    def __init__(self, model_path: str = "models/random_forest_model.pkl"):
        """
        Initialize the diagnostic system with a trained model.

        Args:
            model_path: Path to the trained model file
        """
        self.model = self._load_model(model_path)
        self.model_path = model_path
        self.symptom_names = get_symptom_names()
        self.fault_names = get_fault_names()

    def _load_model(self, model_path: str):
        """Load trained model from disk."""
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model not found at {model_path}")
        model = joblib.load(model_path)
        print(f"Model loaded from {model_path}")
        return model

    def diagnose(self, symptoms: dict) -> dict:
        """
        Diagnose car fault based on provided symptoms.

        Args:
            symptoms: Dictionary of symptoms {symptom_name: 0 or 1}
                     where 1 means the symptom is present, 0 means absent

        Returns:
            Dictionary containing diagnosis results including predicted fault,
            confidence score, and all faults ranked by probability
        """
        # Validate input
        self._validate_symptoms(symptoms)

        # Prepare feature vector
        feature_vector = self._prepare_features(symptoms)

        # Make prediction
        predicted_fault_class = self.model.predict(feature_vector)[0]

        # Get confidence scores
        diagnosis_result = {
            "predicted_fault_class": predicted_fault_class,
            "predicted_fault": self.fault_names[predicted_fault_class],
            "confidence": None,
            "ranked_faults": [],
            "symptoms_present": [
                name for name, value in symptoms.items() if value == 1
            ],
        }

        # Get probability scores if available
        if hasattr(self.model, "predict_proba"):
            probabilities = self.model.predict_proba(feature_vector)[0]
            diagnosis_result["confidence"] = probabilities[predicted_fault_class]

            # Create ranked list of possible faults
            ranked_indices = np.argsort(probabilities)[::-1]
            diagnosis_result["ranked_faults"] = [
                {
                    "fault": self.fault_names[idx],
                    "probability": float(probabilities[idx]),
                }
                for idx in ranked_indices
            ]

        return diagnosis_result

    def _validate_symptoms(self, symptoms: dict) -> None:
        """Validate symptom input."""
        invalid_symptoms = set(symptoms.keys()) - set(self.symptom_names)
        if invalid_symptoms:
            raise ValueError(f"Invalid symptoms: {invalid_symptoms}")

        for value in symptoms.values():
            if value not in [0, 1]:
                raise ValueError("Symptom values must be 0 or 1")

    def _prepare_features(self, symptoms: dict) -> pd.DataFrame:
        """
        Prepare feature vector from symptoms.

        Args:
            symptoms: Dictionary of symptoms

        Returns:
            DataFrame with features in the correct order
        """
        feature_vector = {}
        for symptom in self.symptom_names:
            feature_vector[symptom] = symptoms.get(symptom, 0)

        return pd.DataFrame([feature_vector])

    def get_possible_causes(self, fault_class: int) -> str:
        """
        Get detailed information about possible causes of a fault.

        Args:
            fault_class: Fault class number

        Returns:
            String describing possible causes
        """
        fault_causes = {
            0: "Spark Plug Degradation - The spark plugs are worn out or fouled.\nSolutions: Replace spark plugs, check ignition timing.",
            1: "Engine Timing Issue - The engine timing is off.\nSolutions: Get timing belt/chain inspected, may need replacement.",
            2: "Brake Pad Wear - Brake pads are worn down.\nSolutions: Replace brake pads immediately for safety.",
            3: "Brake Fluid Leak - Loss of brake fluid pressure.\nSolutions: Check for leaks, refill brake fluid, repair brake lines.",
            4: "Fuel Injector Clog - Fuel injectors are clogged or dirty.\nSolutions: Clean fuel injectors, replace if necessary.",
            5: "Cylinder Misfire - One or more cylinders are not firing properly.\nSolutions: Check spark plugs, fuel injectors, compression.",
            6: "Transmission Fluid Low - Transmission fluid level is low.\nSolutions: Check for leaks, top up fluid, service transmission.",
            7: "Cooling System Failure - Radiator, thermostat, or cooling fan issue.\nSolutions: Check coolant level, inspect radiator, test thermostat.",
            8: "Alternator Failure - The alternator is not charging the battery.\nSolutions: Test alternator output, replace if faulty.",
            9: "Suspension Problem - Issues with suspension components.\nSolutions: Inspect shocks, struts, springs, alignment.",
        }
        return fault_causes.get(fault_class, "Unknown fault")

    def display_diagnosis(self, diagnosis: dict) -> None:
        """
        Display diagnosis results in a user-friendly format.

        Args:
            diagnosis: Diagnosis result dictionary
        """
        print("\n" + "=" * 60)
        print("VEHICLE FAULT DIAGNOSIS REPORT")
        print("=" * 60)

        print(f"\nSymptoms Detected:")
        if diagnosis["symptoms_present"]:
            for symptom in diagnosis["symptoms_present"]:
                print(f"  ✓ {symptom.replace('_', ' ').title()}")
        else:
            print("  No symptoms detected")

        print(f"\n{'DIAGNOSIS:':<20} {diagnosis['predicted_fault']}")

        if diagnosis["confidence"] is not None:
            confidence_percent = diagnosis["confidence"] * 100
            print(f"{'Confidence:':<20} {confidence_percent:.1f}%")

        print(f"\nPossible Causes and Solutions:")
        causes = self.get_possible_causes(diagnosis["predicted_fault_class"])
        for line in causes.split("\n"):
            print(f"  {line}")

        if diagnosis["ranked_faults"]:
            print(f"\nOther Possible Faults (ranked by probability):")
            for i, fault_info in enumerate(diagnosis["ranked_faults"][1:6], 1):
                prob_percent = fault_info["probability"] * 100
                print(f"  {i}. {fault_info['fault']:<35} ({prob_percent:5.1f}%)")

        print("\n" + "=" * 60)
        print("RECOMMENDATION: Visit a qualified mechanic for confirmation")
        print("=" * 60 + "\n")

    @staticmethod
    def get_symptom_list() -> dict:
        """Get list of available symptoms from dataset."""
        return SYMPTOMS.copy()
