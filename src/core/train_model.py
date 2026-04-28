"""
Model training module for the car fault diagnosis system
"""

import os
import joblib
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
)
from src.core.dataset import create_synthetic_dataset, get_fault_names


class ModelTrainer:
    """Train and evaluate machine learning models for fault diagnosis."""

    def __init__(self, model_type: str = "random_forest"):
        """
        Initialize the ModelTrainer.

        Args:
            model_type: Type of model - 'decision_tree', 'random_forest', or 'logistic_regression'
        """
        self.model_type = model_type
        self.model = self._initialize_model()
        self.scaler = StandardScaler()
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.performance_metrics = {}

    def _initialize_model(self):
        """Initialize the ML model based on type."""
        if self.model_type == "decision_tree":
            return DecisionTreeClassifier(
                max_depth=10, random_state=42, min_samples_split=5
            )
        elif self.model_type == "random_forest":
            return RandomForestClassifier(
                n_estimators=100, max_depth=15, random_state=42, n_jobs=-1
            )
        elif self.model_type == "logistic_regression":
            return LogisticRegression(max_iter=1000, random_state=42)
        else:
            raise ValueError(f"Unknown model type: {self.model_type}")

    def load_data(
        self,
        X: pd.DataFrame,
        y: pd.Series,
        test_size: float = 0.2,
        random_state: int = 42,
    ):
        """
        Split data into train and test sets.

        Args:
            X: Feature matrix
            y: Target vector
            test_size: Proportion of data for testing
            random_state: Random seed
        """
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )

        # Scale features for logistic regression
        if self.model_type == "logistic_regression":
            self.X_train = self.scaler.fit_transform(self.X_train)
            self.X_test = self.scaler.transform(self.X_test)

        print(
            f"Data loaded: {self.X_train.shape[0]} training samples, {self.X_test.shape[0]} test samples"
        )

    def train(self) -> None:
        """Train the model on training data."""
        if self.X_train is None:
            raise ValueError("Data not loaded. Call load_data() first.")

        print(f"Training {self.model_type} model...")
        self.model.fit(self.X_train, self.y_train)
        print("Model training completed.")

    def evaluate(self) -> dict:
        """
        Evaluate model performance on test set.

        Returns:
            Dictionary of performance metrics
        """
        if self.X_test is None:
            raise ValueError("Data not loaded. Call load_data() first.")

        y_pred = self.model.predict(self.X_test)

        metrics = {
            "accuracy": accuracy_score(self.y_test, y_pred),
            "precision": precision_score(
                self.y_test, y_pred, average="weighted", zero_division=0
            ),
            "recall": recall_score(
                self.y_test, y_pred, average="weighted", zero_division=0
            ),
            "f1": f1_score(self.y_test, y_pred, average="weighted", zero_division=0),
            "classification_report": classification_report(
                self.y_test, y_pred, zero_division=0
            ),
        }

        self.performance_metrics = metrics
        return metrics

    def print_evaluation_results(self) -> None:
        """Print evaluation results."""
        if not self.performance_metrics:
            raise ValueError("Model not evaluated yet. Call evaluate() first.")

        print("\n" + "=" * 50)
        print(f"Model: {self.model_type}")
        print("=" * 50)
        print(f"Accuracy:  {self.performance_metrics['accuracy']:.4f}")
        print(f"Precision: {self.performance_metrics['precision']:.4f}")
        print(f"Recall:    {self.performance_metrics['recall']:.4f}")
        print(f"F1-Score:  {self.performance_metrics['f1']:.4f}")
        print("\nClassification Report:")
        print(self.performance_metrics["classification_report"])
        print("=" * 50 + "\n")

    def save_model(self, filepath: str) -> None:
        """
        Save trained model to disk.

        Args:
            filepath: Path to save the model
        """
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        joblib.dump(self.model, filepath)
        print(f"Model saved to {filepath}")

    def predict(self, X_input: pd.DataFrame) -> np.ndarray:
        """
        Make predictions on new data.

        Args:
            X_input: Feature matrix for prediction

        Returns:
            Array of predicted fault classes
        """
        if self.model_type == "logistic_regression":
            X_input = self.scaler.transform(X_input)
        return self.model.predict(X_input)

    def predict_proba(self, X_input: pd.DataFrame) -> np.ndarray:
        """
        Get prediction probabilities (confidence scores).

        Args:
            X_input: Feature matrix for prediction

        Returns:
            Array of prediction probabilities
        """
        if self.model_type == "logistic_regression":
            X_input = self.scaler.transform(X_input)
        if hasattr(self.model, "predict_proba"):
            return self.model.predict_proba(X_input)
        else:
            raise ValueError(
                f"{self.model_type} does not support probability predictions"
            )


def train_and_save_models(output_dir: str = "models") -> None:
    """
    Train all three models and save them.

    Args:
        output_dir: Directory to save models
    """
    print("Generating synthetic dataset...")
    X, y = create_synthetic_dataset(n_samples=500)

    model_types = ["decision_tree", "random_forest", "logistic_regression"]

    for model_type in model_types:
        print(f"\n{'='*60}")
        print(f"Training {model_type.upper()} Model")
        print(f"{'='*60}")

        trainer = ModelTrainer(model_type=model_type)
        trainer.load_data(X, y)
        trainer.train()
        trainer.evaluate()
        trainer.print_evaluation_results()

        model_path = os.path.join(output_dir, f"{model_type}_model.pkl")
        trainer.save_model(model_path)

    print(f"\nAll models trained and saved to '{output_dir}/' directory")


if __name__ == "__main__":
    train_and_save_models()
