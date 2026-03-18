import os
import sys
import yaml
import logging
import numpy as np
import pandas as pd

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data_ingestion import DataIngestion
from src.data_preprocessing import DataPreprocessor
from src.feature_engineering import FeatureEngineer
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
    with open(path, "r", encoding="cp1252") as f:
        return yaml.safe_load(f)


def run_inference(input_data, config_path: str = "configs/config.yaml") -> dict:
    """
    Run inference using the Production model from MLflow Registry.

    Args:
        input_data : str  → file path for image/text file
                     dict → feature key-value pairs for tabular
                     str  → raw text string for sentiment/text
        config_path: str  → path to config YAML

    Returns:
        dict: {
            "predictions"  : list of predicted labels,
            "probabilities": list of class probabilities (if available),
            "data_type"    : data type used,
            "model_name"   : registered model name
        }
    """
    logger.info("=" * 60)
    logger.info("   MLFlow Orchestrator — Inference Pipeline Started")
    logger.info("=" * 60)

    # ── Load Config ────────────────────────────────────────────────
    config    = load_config(config_path)
    data_type = config["data"]["type"]
    logger.info(f"Data Type : {data_type.upper()}")

    # ── STEP 1: Load Production Model ──────────────────────────────
    logger.info("─" * 40)
    logger.info("STEP 1: Loading Production Model")
    logger.info("─" * 40)

    registry = ModelRegistry(config)
    model    = registry.load_production_model()
    logger.info(f"Model loaded: {config['mlflow']['model_name']} ✅")

    # ── STEP 2: Prepare Input ──────────────────────────────────────
    logger.info("─" * 40)
    logger.info("STEP 2: Preparing Input Data")
    logger.info("─" * 40)

    preparers = {
        "tabular": _prepare_tabular,
        "image":   _prepare_image,
        "text":    _prepare_text,
    }

    if data_type not in preparers:
        raise ValueError(
            f"Unsupported data type: '{data_type}'. "
            f"Supported: {list(preparers.keys())}"
        )

    X = preparers[data_type](input_data, config)
    logger.info(f"Input shape : {X.shape}")

    # ── STEP 3: Predict ────────────────────────────────────────────
    logger.info("─" * 40)
    logger.info("STEP 3: Running Prediction")
    logger.info("─" * 40)

    predictions   = model.predict(X)
    probabilities = None

    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(X).tolist()
        logger.info(f"Probabilities : {probabilities}")

    logger.info(f"Predictions : {predictions.tolist()}")

    # ── STEP 4: Decode Labels ──────────────────────────────────────
    # Convert integer predictions back to original labels if possible
    decoded = _decode_predictions(predictions, config, data_type)

    result = {
        "predictions":   decoded,
        "probabilities": probabilities,
        "data_type":     data_type,
        "model_name":    config["mlflow"]["model_name"]
    }

    logger.info("=" * 60)
    logger.info("   Inference Pipeline Completed ✅")
    logger.info("=" * 60)

    return result


# ── Input Preparers ────────────────────────────────────────────────────────────

def _prepare_tabular(input_data, config: dict) -> np.ndarray:
    """
    Prepare tabular input for prediction.

    Args:
        input_data (dict): Feature key-value pairs
                           e.g. {"review": "This product is great!"}

    Returns:
        np.ndarray: Transformed feature array
    """
    import joblib as joblib_module
    
    data_config  = config["data"]["tabular"]
    text_col     = data_config.get("text_column")

    if isinstance(input_data, str):
        # Raw string input → wrap into expected text column
        if text_col:
            input_data = {text_col: input_data}
        else:
            raise ValueError(
                "Received raw string but no 'text_column' defined in config."
            )

    if not isinstance(input_data, dict):
        raise ValueError(
            f"Tabular input must be a dict or string. Got: {type(input_data)}"
        )

    df = pd.DataFrame([input_data])
    logger.info(f"Input DataFrame:\n{df}")

    # If text column present → apply TF-IDF using saved vectorizer
    if text_col and text_col in df.columns:
        try:
            # Load saved TF-IDF vectorizer from training
            tfidf_path = "artifacts/tfidf_vectorizer.pkl"
            if os.path.exists(tfidf_path):
                tfidf = joblib_module.load(tfidf_path)
                logger.info(f"Loaded TF-IDF vectorizer from {tfidf_path}")
                X_transformed = tfidf.transform(df[text_col]).toarray()
                return X_transformed
        except Exception as e:
            logger.warning(f"Could not load saved TF-IDF vectorizer: {e}")
        
        # Fallback: use FeatureEngineer to fit new one
        engineer = FeatureEngineer(config)
        X_transformed, _ = engineer.transform(
            df[text_col],
            df[text_col]   # dummy test = train for single prediction
        )
        return X_transformed[:1]

    # Numeric tabular input → use saved scaler if available
    try:
        scaler_path = "artifacts/standard_scaler.pkl"
        if os.path.exists(scaler_path):
            scaler = joblib_module.load(scaler_path)
            logger.info(f"Loaded StandardScaler from {scaler_path}")
            X_transformed = scaler.transform(df.values)
            return X_transformed
    except Exception as e:
        logger.warning(f"Could not load saved scaler: {e}")
    
    # Fallback: use FeatureEngineer
    engineer = FeatureEngineer(config)
    X_transformed, _ = engineer.transform(df.values, df.values)
    return X_transformed[:1]


def _prepare_image(input_data, config: dict) -> np.ndarray:
    """
    Prepare image input for prediction.

    Args:
        input_data (str): Path to image file

    Returns:
        np.ndarray: Flattened normalized image array
    """
    from PIL import Image

    if not isinstance(input_data, str):
        raise ValueError(f"Image input must be a file path string. Got: {type(input_data)}")

    if not os.path.exists(input_data):
        raise FileNotFoundError(f"Image file not found: {input_data}")

    data_config = config["data"]["image"]
    image_size  = tuple(data_config.get("image_size", [224, 224]))
    color_mode  = data_config.get("color_mode", "RGB")

    img       = Image.open(input_data).convert(color_mode)
    img       = img.resize(image_size)
    img_array = np.array(img).astype("float32") / 255.0
    img_flat  = img_array.reshape(1, -1)

    logger.info(f"Image prepared: {input_data} → shape {img_flat.shape}")
    return img_flat


def _prepare_text(input_data, config: dict) -> np.ndarray:
    """
    Prepare text input for prediction.

    Args:
        input_data (str): Raw text string or path to text file

    Returns:
        np.ndarray: TF-IDF transformed feature array
    """
    if not isinstance(input_data, str):
        raise ValueError(f"Text input must be a string. Got: {type(input_data)}")

    # Check if it's a file path
    if os.path.exists(input_data):
        with open(input_data, "r", encoding="utf-8") as f:
            text = f.read()
        logger.info(f"Loaded text from file: {input_data}")
    else:
        text = input_data
        logger.info(f"Using raw text input: '{text[:100]}...'")

    engineer    = FeatureEngineer(config)
    text_series = pd.Series([text])

    X_transformed, _ = engineer.transform(text_series, text_series)
    return X_transformed[:1]


# ── Label Decoder ──────────────────────────────────────────────────────────────

def _decode_predictions(predictions, config: dict, data_type: str) -> list:
    """
    Decode integer predictions back to original label strings if possible.

    Args:
        predictions : np.ndarray of predicted integers or strings
        config      : full config dict
        data_type   : "tabular" | "image" | "text"

    Returns:
        list: Human-readable predictions
    """
    # If predictions are already strings, return as-is
    if predictions.dtype == object:
        return predictions.tolist()

    # Try to map back using known sentiment labels
    target_col = config["data"][data_type].get("target_column", "")

    # Common sentiment mappings
    sentiment_maps = {
        0: "negative",
        1: "positive",
        2: "neutral"
    }

    decoded = []
    for pred in predictions:
        if pred in sentiment_maps and "sentiment" in target_col.lower():
            decoded.append(sentiment_maps[pred])
        else:
            decoded.append(int(pred))

    logger.info(f"Decoded predictions: {decoded}")
    return decoded


# ── Entry Point ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Run Inference Pipeline")
    parser.add_argument(
        "--input",
        type=str,
        required=True,
        help=(
            "Input for prediction:\n"
            "  Tabular : 'This movie was amazing!'  (raw text)\n"
            "  Image   : 'data/raw/images/test.jpg' (file path)\n"
            "  Text    : 'data/raw/text/sample.txt' (file path)\n"
        )
    )
    parser.add_argument(
        "--config",
        type=str,
        default="configs/config.yaml",
        help="Path to config YAML file"
    )

    args   = parser.parse_args()
    result = run_inference(args.input, config_path=args.config)

    print("\n" + "=" * 40)
    print("   INFERENCE RESULT")
    print("=" * 40)
    print(f"  Prediction  : {result['predictions']}")
    if result["probabilities"]:
        print(f"  Probability : {result['probabilities']}")
    print(f"  Data Type   : {result['data_type']}")
    print(f"  Model       : {result['model_name']}")
    print("=" * 40)