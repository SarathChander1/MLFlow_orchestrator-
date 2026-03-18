import logging
import mlflow
import mlflow.sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from xgboost import XGBClassifier

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)
logger = logging.getLogger(__name__)


class ModelTrainer:
    def __init__(self, config: dict):
        self.data_type = config["data"]["type"]
        self.model_config = config["model"][self.data_type]
        self.model_type = self.model_config["type"]
        self.hyperparams = self.model_config["hyperparameters"]
        self.experiment_name = config["project"]["experiment_name"]
        self.tracking_uri = config["mlflow"]["tracking_uri"]
        self.model = None
        self.run_id = None

    def _build_model(self):
        """Build model based on data type and config."""

        # ── Tabular Models ─────────────────────────────────────────
        tabular_models = {
            "RandomForest":      RandomForestClassifier,
            "LogisticRegression": LogisticRegression,
            "XGBoost":           XGBClassifier,
            "SVM":               SVC,
        }

        # ── Image Models ───────────────────────────────────────────
        # Images use sklearn-compatible models after flattening
        image_models = {
            "RandomForest":      RandomForestClassifier,
            "SVM":               SVC,
            "LogisticRegression": LogisticRegression,
        }

        # ── Text Models ────────────────────────────────────────────
        text_models = {
            "TFIDFClassifier":   LogisticRegression,
            "RandomForest":      RandomForestClassifier,
            "SVM":               SVC,
        }

        model_map = {
            "tabular": tabular_models,
            "image":   image_models,
            "text":    text_models,
        }

        available = model_map.get(self.data_type, {})

        if self.model_type not in available:
            raise ValueError(
                f"Model '{self.model_type}' not supported for data type '{self.data_type}'. "
                f"Available: {list(available.keys())}"
            )

        # Filter only valid hyperparams for sklearn models
        valid_params = self._filter_hyperparams(available[self.model_type])
        logger.info(f"Building: {self.model_type} for {self.data_type} data")
        return available[self.model_type](**valid_params)

    def _filter_hyperparams(self, model_class) -> dict:
        """Only pass hyperparams that the model actually accepts."""
        import inspect
        valid_keys = inspect.signature(model_class.__init__).parameters.keys()
        filtered = {k: v for k, v in self.hyperparams.items() if k in valid_keys}
        return filtered

    def train(self, X_train, y_train) -> tuple:
        """Train model and log to MLflow."""
        mlflow.set_tracking_uri(self.tracking_uri)
        mlflow.set_experiment(self.experiment_name)

        with mlflow.start_run(run_name=f"{self.data_type}_{self.model_type}_run") as run:
            self.run_id = run.info.run_id
            logger.info(f"MLflow Run ID: {self.run_id}")

            self.model = self._build_model()

            # Log params
            mlflow.log_param("data_type", self.data_type)
            mlflow.log_param("model_type", self.model_type)
            mlflow.log_params(self._filter_hyperparams(type(self.model)))

            # Train
            logger.info(f"Training {self.model_type} on {self.data_type} data...")
            self.model.fit(X_train, y_train)
            logger.info("Training complete ✅")

            # Log model
            mlflow.sklearn.log_model(
                sk_model=self.model,
                artifact_path="model"
            )

        return self.model, self.run_id