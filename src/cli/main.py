"""
Main application module for the AI-Based Car Fault Diagnosis System
"""

import os
import sys
from src.core.predict import FaultDiagnosticSystem
from src.core.train_model import train_and_save_models
from src.core.utils import (
    create_directories,
    get_user_symptoms,
    display_menu,
    display_symptoms_list,
    confirm_action,
    get_available_models,
    validate_model_path,
)


class DiagnosisApp:
    """Main application for car fault diagnosis."""

    def __init__(self):
        """Initialize the application."""
        self.diagnostic_system = None
        self.setup()

    def setup(self):
        """Setup application directories and load default model."""
        # Create necessary directories
        create_directories(["models", "data"])

        # Check if trained models exist, if not train them
        if not self._check_trained_models():
            print("\nNo trained models found. Starting training process...")
            train_and_save_models()

        # Load the default model
        self.load_model("models/random_forest_model.pkl")

    def _check_trained_models(self) -> bool:
        """Check if trained models exist."""
        models_dir = "models"
        if not os.path.exists(models_dir):
            return False

        model_files = [f for f in os.listdir(models_dir) if f.endswith("_model.pkl")]
        return len(model_files) > 0

    def load_model(self, model_path: str) -> None:
        """
        Load a specific model.

        Args:
            model_path: Path to the model file
        """
        try:
            self.diagnostic_system = FaultDiagnosticSystem(model_path=model_path)
            print(f"Diagnostic system ready with model: {model_path}")
        except FileNotFoundError as e:
            print(f"Error: {e}")
            print("Please train models first or provide a valid model path.")
            sys.exit(1)

    def run_diagnosis(self) -> None:
        """Run the diagnosis workflow."""
        if self.diagnostic_system is None:
            print("Error: Diagnostic system not initialized")
            return

        try:
            # Get symptoms from user
            symptoms = get_user_symptoms()

            # Check if any symptoms were selected
            if sum(symptoms.values()) == 0:
                print("\n⚠︝  No symptoms selected. Unable to provide diagnosis.")
                return

            # Perform diagnosis
            diagnosis = self.diagnostic_system.diagnose(symptoms)

            # Display results
            self.diagnostic_system.display_diagnosis(diagnosis)

        except ValueError as e:
            print(f"\n❌ Error: {e}")
        except KeyError as e:
            print(f"\n❌ Error: Invalid symptom key {e}")
            print("Please try again and select valid symptoms.")
        except Exception as e:
            print(f"\n❌ Unexpected error: {e}")
            import traceback
            traceback.print_exc()

    def train_models(self) -> None:
        """Train new models."""
        if confirm_action("\nThis will retrain all models. Continue?"):
            print("\nStarting model training...")
            train_and_save_models()
            print("✓ Models trained successfully!")

            # Reload the default model
            self.load_model("models/random_forest_model.pkl")

    def show_available_models(self) -> None:
        """Display available models and allow user to switch."""
        available_models = get_available_models()

        if not available_models:
            print("\n❌ No models found. Please train models first.")
            return

        print("\n" + "=" * 60)
        print("AVAILABLE MODELS")
        print("=" * 60)

        for idx, model_path in enumerate(available_models, 1):
            model_name = os.path.basename(model_path).replace("_model.pkl", "").upper()
            print(f"{idx}. {model_name} ({model_path})")

        print("=" * 60)

        try:
            choice = input("Select a model (or press Enter to skip): ").strip()
            if choice and choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(available_models):
                    self.load_model(available_models[idx])
                    print("✓ Model loaded successfully!")
                else:
                    print("❌ Invalid selection")
        except (ValueError, IndexError):
            print("❌ Invalid input")

    def main_menu(self) -> None:
        """Display main menu and handle user choices."""
        while True:
            choice = display_menu()

            if choice == "1":
                self.run_diagnosis()
            elif choice == "2":
                self.train_models()
            elif choice == "3":
                display_symptoms_list()
            elif choice == "4":
                print("\n👋 Thank you for using the Car Fault Diagnosis System!")
                print("Remember to visit a professional mechanic for repairs.\n")
                sys.exit(0)
            else:
                print("❌ Invalid choice. Please select 1-4.")


def main():
    """Main entry point for the application."""
    print("\n" + "=" * 60)
    print("🚗 AI-BASED CAR FAULT DIAGNOSIS SYSTEM 🚗")
    print("=" * 60)

    try:
        app = DiagnosisApp()
        app.main_menu()
    except KeyboardInterrupt:
        print("\n\n⚠︝  Application interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
