import logging
import numpy as np
import pandas as pd
import mlflow
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.feature_extraction.text import TfidfVectorizer

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)
logger = logging.getLogger(__name__)


class FeatureEngineer:
    def __init__(self, config: dict):
        self.config      = config  # Store full config for later access
        self.data_type   = config["data"]["type"]
        self.data_config = config["data"][self.data_type]
        self.model_config = config["model"][self.data_type]

        # Tabular tools
        self.scaler           = StandardScaler()
        self.encoders         = {}
        self.encoded_columns  = []

        # Text / Sentiment tools
        self.tfidf         = None
        self.label_encoder = LabelEncoder()

        self.scaled = False

    def encode_categoricals(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Encode categorical columns.
        Skips: target column, text column, id, date, user columns.
        """
        df         = df.copy()
        target_col = self.data_config.get("target_column")
        text_col   = self.data_config.get("text_column")

        # Columns to skip — these are handled separately
        skip_cols = [c for c in [target_col, text_col] if c]

        # Also skip high cardinality / irrelevant columns for sentiment140
        skip_cols += ["id", "date", "user", "query"]

        cat_cols = [
            c for c in df.select_dtypes(include=["object", "category"]).columns
            if c not in skip_cols
        ]

        if not cat_cols:
            logger.info("No categorical columns to encode (skipped irrelevant columns)")
            return df

        for col in cat_cols:
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col].astype(str))
            self.encoders[col] = le
            self.encoded_columns.append(col)
            logger.info(f"Encoded: '{col}' ({len(le.classes_)} classes)")

        return df


    def encode_labels(self, y_train, y_test):
        """
        Encode string labels to integers.
        Handles mixed types, Sentiment140 (0/2/4), and string labels.
        """
        # Step 1: Convert to string first to handle mixed types
        y_train = pd.Series(y_train).astype(str).str.strip()
        y_test  = pd.Series(y_test).astype(str).str.strip()

        # Step 2: Remove any rows where label is the word "sentiment" (header leak)
        y_train = y_train[y_train != "sentiment"]
        y_test  = y_test[y_test != "sentiment"]

        logger.info(f"Unique label values (train): {sorted(y_train.unique())}")

        # Step 3: Convert back to numeric if possible
        try:
            y_train = y_train.astype(int)
            y_test  = y_test.astype(int)

            unique_vals = sorted(y_train.unique())
            logger.info(f"Numeric labels found: {unique_vals}")

            # Sentiment140 uses 0=negative, 2=neutral, 4=positive
            # Remap to 0, 1, 2
            if 4 in unique_vals:
                mapping = {0: 0, 2: 1, 4: 2}
                y_train = y_train.map(mapping)
                y_test  = y_test.map(mapping)
                logger.info("Remapped Sentiment140: {0->negative, 2->neutral, 4->positive} to {0, 1, 2}")

            return y_train.values, y_test.values

        except ValueError:
            # Labels are strings like "positive"/"negative"
            logger.info("String labels detected, applying LabelEncoder")
            y_train_enc = self.label_encoder.fit_transform(y_train)
            y_test_enc  = self.label_encoder.transform(y_test)

            mapping = dict(zip(
                self.label_encoder.classes_,
                self.label_encoder.transform(self.label_encoder.classes_)
            ))
            logger.info(f"Label mapping: {mapping}")
            return y_train_enc, y_test_enc


    def transform(self, X_train, X_test):
        """Route to correct transformer based on data type."""
        transformers = {
            "tabular": self._transform_tabular,
            "image":   self._transform_image,
            "text":    self._transform_text,
        }
        return transformers[self.data_type](X_train, X_test)

    # ── Tabular ────────────────────────────────────────────────────
    def _transform_tabular(self, X_train, X_test):
        """
        For sentiment CSV: if X is text Series → use TF-IDF
        If X is numeric DataFrame → use StandardScaler
        """
        # Check if X is a text Series (sentiment analysis case)
        if isinstance(X_train, pd.Series) and X_train.dtype == object:
            logger.info("Detected text Series → applying TF-IDF")
            return self._transform_text(X_train, X_test)

        # Numeric tabular → scale
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled  = self.scaler.transform(X_test)
        self.scaled    = True
        logger.info("Numerical features scaled")
        return X_train_scaled, X_test_scaled

    # ── Image ──────────────────────────────────────────────────────
    def _transform_image(self, X_train, X_test):
        logger.info(f"Image features → Train: {X_train.shape} | Test: {X_test.shape}")
        return X_train, X_test

    # ── Text / Sentiment ───────────────────────────────────────────
    def _transform_text(self, X_train, X_test):
        """Apply TF-IDF vectorization."""
        # For text data, use text model config if available
        # Otherwise fall back to current model config
        if "text" in self.config.get("model", {}):
            text_model_config = self.config["model"]["text"]
            hyperparams = text_model_config.get("hyperparameters", {})
        else:
            hyperparams = self.model_config.get("hyperparameters", {})
        
        max_features = hyperparams.get("max_features", 500)
        ngram_range  = tuple(hyperparams.get("ngram_range", [1, 1]))

        self.tfidf = TfidfVectorizer(
            max_features=max_features,
            ngram_range=ngram_range,
            stop_words="english",
            sublinear_tf=True
        )

        X_train_tfidf = self.tfidf.fit_transform(X_train).toarray()
        X_test_tfidf  = self.tfidf.transform(X_test).toarray()

        logger.info(
            f"TF-IDF done → "
            f"Train: {X_train_tfidf.shape} | "
            f"Test:  {X_test_tfidf.shape}"
        )
        return X_train_tfidf, X_test_tfidf

    # ── MLflow Logging ─────────────────────────────────────────────
    def log_feature_info(self, X_train):
        try:
            mlflow.log_param("data_type",       self.data_type)
            mlflow.log_param("num_features",    X_train.shape[1] if hasattr(X_train, "shape") else "N/A")
            mlflow.log_param("scaling_applied", self.scaled)
            if self.tfidf:
                mlflow.log_param("tfidf_max_features", self.tfidf.max_features)
                mlflow.log_param("tfidf_ngram_range",  str(self.tfidf.ngram_range))
            logger.info("Feature info logged to MLflow")
        except Exception as e:
            logger.warning(f"MLflow log failed: {e}")