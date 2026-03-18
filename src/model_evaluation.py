import logging
import mlflow
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    ConfusionMatrixDisplay,
    classification_report
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)
logger = logging.getLogger(__name__)


class ModelEvaluator:
    def __init__(self, config: dict):
        """
        Initialize ModelEvaluator with config.

        Args:
            config (dict): Configuration dictionary loaded from config.yaml
        """
        self.tracking_uri = config["mlflow"]["tracking_uri"]
        self.metrics = {}

    def evaluate(self, model, X_test, y_test, run_id: str) -> dict:
        """
        Evaluate trained model and log metrics to MLflow.

        Args:
            model: Trained model
            X_test: Test features
            y_test: True labels
            run_id (str): MLflow run ID to log metrics into

        Returns:
            dict: Dictionary of all computed metrics
        """
        mlflow.set_tracking_uri(self.tracking_uri)

        y_pred = model.predict(X_test)

        self.metrics = {
            "accuracy":  round(accuracy_score(y_test, y_pred), 4),
            "precision": round(precision_score(y_test, y_pred, average="weighted", zero_division=0), 4),
            "recall":    round(recall_score(y_test, y_pred, average="weighted", zero_division=0), 4),
            "f1_score":  round(f1_score(y_test, y_pred, average="weighted", zero_division=0), 4),
        }

        # Log metrics to existing MLflow run
        with mlflow.start_run(run_id=run_id):
            mlflow.log_metrics(self.metrics)

            # Save and log confusion matrix
            self._log_confusion_matrix(y_test, y_pred, run_id)

        # Print classification report
        report = classification_report(y_test, y_pred, zero_division=0)
        logger.info(f"\nClassification Report:\n{report}")
        logger.info(f"Metrics: {self.metrics}")

        return self.metrics

    def _log_confusion_matrix(self, y_test, y_pred, run_id: str):
        """
        Generate, save, and log confusion matrix to MLflow.

        Args:
            y_test: True labels
            y_pred: Predicted labels
            run_id (str): MLflow run ID
        """
        try:
            cm = confusion_matrix(y_test, y_pred)
            disp = ConfusionMatrixDisplay(confusion_matrix=cm)

            fig, ax = plt.subplots(figsize=(8, 6))
            disp.plot(ax=ax, colorbar=True)
            ax.set_title("Confusion Matrix")

            save_path = "confusion_matrix.png"
            plt.savefig(save_path, bbox_inches="tight")
            plt.close(fig)

            mlflow.log_artifact(save_path)
            logger.info(f"Confusion matrix saved and logged ✅")

        except Exception as e:
            logger.warning(f"Could not log confusion matrix: {e}")

    def meets_threshold(self, threshold: float = 0.75) -> bool:
        """
        Check if model accuracy meets the minimum threshold.

        Args:
            threshold (float): Minimum accuracy required

        Returns:
            bool: True if accuracy >= threshold
        """
        if not self.metrics:
            raise RuntimeError("No metrics found. Run evaluate() first.")

        result = self.metrics["accuracy"] >= threshold
        logger.info(
            f"Accuracy {self.metrics['accuracy']} "
            f"{'meets ✅' if result else 'does NOT meet ❌'} "
            f"threshold of {threshold}"
        )
        return result

    def get_metrics(self) -> dict:
        """Return the last computed metrics."""
        return self.metrics


# ── Quick test when running file directly ──────────────────────────────────────
if __name__ == "__main__":
    import numpy as np
    from sklearn.ensemble import RandomForestClassifier

    mock_config = {
        "mlflow": {"tracking_uri": "mlruns"}
    }

    X = np.random.rand(100, 5)
    y = np.random.randint(0, 2, 100)

    model = RandomForestClassifier(n_estimators=10, random_state=42)
    model.fit(X[:80], y[:80])

    evaluator = ModelEvaluator(mock_config)
    print("⚠️  Skipping MLflow logging in standalone test.")
    y_pred = model.predict(X[80:])
    acc = accuracy_score(y[80:], y_pred)
    print(f"✅ Accuracy: {acc:.4f}")