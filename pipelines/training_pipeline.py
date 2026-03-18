import os
import sys
import yaml
import logging

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data_ingestion import DataIngestion
from src.data_preprocessing import DataPreprocessor
from src.feature_engineering import FeatureEngineer
from src.model_training import ModelTrainer
from src.model_evaluation import ModelEvaluator
from src.model_registry import ModelRegistry

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)
logger = logging.getLogger(__name__)


def load_config(path: str = "configs/config.yaml") -> dict:
    """Load YAML config file."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"Config not found at: {path}")
    with open(path, "r") as f:
        return yaml.safe_load(f)


def run_training_pipeline(config_path: str = "configs/config.yaml"):
    """
    Orchestrates the full training pipeline:
    Ingest → Preprocess → Feature Engineer → Train → Evaluate → Register
    """
    logger.info("=" * 60)
    logger.info("   MLFlow Orchestrator — Training Pipeline Started")
    logger.info("=" * 60)

    # ── Load Config ────────────────────────────────────────────────
    config    = load_config(config_path)
    data_type = config["data"]["type"]
    logger.info(f"Data Type : {data_type.upper()}")

    # ── STEP 1: Data Ingestion ─────────────────────────────────────
    logger.info("─" * 40)
    logger.info("STEP 1: Data Ingestion")
    logger.info("─" * 40)

    ingestion = DataIngestion(config)
    data      = ingestion.load_data()
    ingestion.validate_data(data)

    summary = ingestion.get_data_summary(data)
    logger.info(f"Data Summary: {summary}")

    # ── STEP 2: Data Preprocessing ─────────────────────────────────
    logger.info("─" * 40)
    logger.info("STEP 2: Data Preprocessing")
    logger.info("─" * 40)

    preprocessor = DataPreprocessor(config)
    data         = preprocessor.clean(data)
    preprocessor.save_processed(data)

    # ── STEP 3: Feature Engineering ────────────────────────────────
    logger.info("─" * 40)
    logger.info("STEP 3: Feature Engineering")
    logger.info("─" * 40)

    engineer = FeatureEngineer(config)

    # Encode non-text categorical columns (tabular only)
    if data_type == "tabular":
        target_col = config["data"]["tabular"].get("target_column")
        text_col   = config["data"]["tabular"].get("text_column")
        keep_cols  = [c for c in [target_col, text_col] if c and c in data.columns]
        data       = data[keep_cols]
        logger.info(f"Kept columns for training: {keep_cols}")

        data = engineer.encode_categoricals(data)
    # Split data into train / test
    X_train, X_test, y_train, y_test = preprocessor.split(data)

    # Encode string labels → integers (e.g. positive/negative → 1/0)
    y_train, y_test = engineer.encode_labels(y_train, y_test)

    # Apply TF-IDF / Scaling / Image flattening
    X_train, X_test = engineer.transform(X_train, X_test)
    engineer.log_feature_info(X_train)

    # Save the preprocessor artifacts (scaler, tfidf, encoders) for inference
    import joblib
    artifact_dir = "artifacts"
    os.makedirs(artifact_dir, exist_ok=True)
    
    if engineer.tfidf:
        tfidf_path = os.path.join(artifact_dir, "tfidf_vectorizer.pkl")
        joblib.dump(engineer.tfidf, tfidf_path)
        logger.info(f"TF-IDF vectorizer saved to: {tfidf_path}")
    
    if engineer.scaled:
        scaler_path = os.path.join(artifact_dir, "standard_scaler.pkl")
        joblib.dump(engineer.scaler, scaler_path)
        logger.info(f"StandardScaler saved to: {scaler_path}")

    logger.info(f"X_train shape : {X_train.shape}")
    logger.info(f"X_test shape  : {X_test.shape}")
    logger.info(f"y_train shape : {y_train.shape}")
    logger.info(f"y_test shape  : {y_test.shape}")

    # ── STEP 4: Model Training ─────────────────────────────────────
    logger.info("─" * 40)
    logger.info("STEP 4: Model Training")
    logger.info("─" * 40)

    trainer       = ModelTrainer(config)
    model, run_id = trainer.train(X_train, y_train)
    logger.info(f"Run ID : {run_id}")

    # ── STEP 5: Model Evaluation ───────────────────────────────────
    logger.info("─" * 40)
    logger.info("STEP 5: Model Evaluation")
    logger.info("─" * 40)

    evaluator = ModelEvaluator(config)
    metrics   = evaluator.evaluate(model, X_test, y_test, run_id)

    logger.info("\n📊 Evaluation Results:")
    logger.info("─" * 30)
    for k, v in metrics.items():
        logger.info(f"   {k:<12} : {v:.4f}")
    logger.info("─" * 30)

    # ── STEP 6: Model Registration ─────────────────────────────────
    logger.info("─" * 40)
    logger.info("STEP 6: Model Registration")
    logger.info("─" * 40)

    threshold = config.get("evaluation", {}).get("accuracy_threshold", 0.75)

    if evaluator.meets_threshold(threshold):
        registry = ModelRegistry(config)
        version  = registry.register(run_id)
        registry.promote_to_staging(version)
        logger.info(f"Model v{version} promoted to Staging ✅")
        # Also promote to Production if threshold is met
        registry.promote_to_production(version)
        logger.info(f"Model v{version} promoted to Production ✅")
    else:
        logger.warning(
            f"Accuracy {metrics['accuracy']} is below "
            f"threshold {threshold}. Skipping registration ❌"
        )

    logger.info("=" * 60)
    logger.info("   Training Pipeline Completed ✅")
    logger.info(f"   MLflow UI → mlflow ui --backend-store-uri mlruns")
    logger.info("=" * 60)

    return model, run_id, metrics


if __name__ == "__main__":
    run_training_pipeline()