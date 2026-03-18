import os
import re
import json
import logging
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)
logger = logging.getLogger(__name__)


class DataPreprocessor:
    def __init__(self, config: dict):
        self.data_type      = config["data"]["type"]
        self.data_config    = config["data"][self.data_type]
        self.test_size      = self.data_config["test_size"]
        self.random_state   = self.data_config["random_state"]
        self.processed_path = self.data_config["processed_path"]

    # ══════════════════════════════════════════════════════════════
    # PUBLIC METHODS
    # ══════════════════════════════════════════════════════════════

    def clean(self, data):
        """Route to correct cleaner based on data type."""
        cleaners = {
            "tabular": self._clean_tabular,
            "image":   self._clean_images,
            "text":    self._clean_text,
        }
        if self.data_type not in cleaners:
            raise ValueError(f"Unsupported data type: '{self.data_type}'")

        logger.info(f"Cleaning '{self.data_type}' data...")
        return cleaners[self.data_type](data)

    def split(self, data):
        """Route to correct splitter based on data type."""
        splitters = {
            "tabular": self._split_tabular,
            "image":   self._split_images,
            "text":    self._split_text,
        }
        if self.data_type not in splitters:
            raise ValueError(f"Unsupported data type: '{self.data_type}'")

        logger.info(f"Splitting '{self.data_type}' data...")
        return splitters[self.data_type](data)

    def save_processed(self, data):
        """Save cleaned data to processed path."""
        os.makedirs(os.path.dirname(self.processed_path), exist_ok=True)

        if isinstance(data, pd.DataFrame):
            ext = os.path.splitext(self.processed_path)[1].lower()
            if ext == ".json":
                data.to_json(self.processed_path, orient="records", indent=2)
            else:
                data.to_csv(self.processed_path, index=False)
            logger.info(f"Processed data saved to: {self.processed_path}")
        else:
            logger.info("Skipping save for non-DataFrame data (image)")

    # ══════════════════════════════════════════════════════════════
    # TABULAR
    # ══════════════════════════════════════════════════════════════

    def _clean_tabular(self, df: pd.DataFrame) -> pd.DataFrame:
        initial    = df.shape[0]
        target_col = self.data_config.get("target_column")
        text_col   = self.data_config.get("text_column")

        # ── Step 1: Strip whitespace from all string columns ──────
        for col in df.select_dtypes(include="object").columns:
            df[col] = df[col].astype(str).str.strip()

        # ── Step 2: Drop duplicates ───────────────────────────────
        df = df.drop_duplicates()
        logger.info(f"After drop_duplicates: {df.shape[0]} rows")

        # ── Step 3: Drop nulls ────────────────────────────────────
        df = df.dropna()
        logger.info(f"After dropna: {df.shape[0]} rows")

        # ── Step 4: Remove header-leak rows ───────────────────────
        # Happens when CSV header row gets duplicated into data
        if target_col and target_col in df.columns:
            before = df.shape[0]
            df     = df[df[target_col].astype(str).str.lower() != target_col.lower()]
            removed = before - df.shape[0]
            if removed > 0:
                logger.info(f"Removed {removed} header-leak rows from '{target_col}'")

        # ── Step 5: Validate and clean target column ──────────────
        if target_col and target_col in df.columns:
            df = self._clean_target_column(df, target_col)

        # ── Step 6: Clean text column ─────────────────────────────
        if text_col and text_col in df.columns:
            before      = df.shape[0]
            df[text_col] = df[text_col].astype(str).apply(self._clean_text_string)
            df           = df[df[text_col].str.len() > 0]
            logger.info(
                f"Text column '{text_col}' cleaned | "
                f"Removed {before - df.shape[0]} empty rows"
            )

        logger.info(f"Tabular cleaned: {initial} → {df.shape[0]} rows")
        return df

    def _clean_target_column(self, df: pd.DataFrame, target_col: str) -> pd.DataFrame:
        """
        Clean and validate the target column.
        Handles:
          - Sentiment140 format : 0, 2, 4    (int or str)
          - Binary              : 0, 1        (int or str)
          - String labels       : positive, negative, neutral
        """
        col_vals = df[target_col].astype(str).str.strip().str.lower()

        # Detect Sentiment140 format (0, 2, 4)
        sentiment140_vals = {"0", "2", "4"}
        if col_vals.isin(sentiment140_vals).sum() > len(df) * 0.5:
            before = df.shape[0]
            df     = df[col_vals.isin(sentiment140_vals)]
            logger.info(
                f"Sentiment140 labels detected (0/2/4) | "
                f"Removed {before - df.shape[0]} invalid rows"
            )
            return df

        # Detect binary numeric format (0, 1)
        binary_vals = {"0", "1"}
        if col_vals.isin(binary_vals).sum() > len(df) * 0.5:
            before = df.shape[0]
            df     = df[col_vals.isin(binary_vals)]
            logger.info(
                f"Binary labels detected (0/1) | "
                f"Removed {before - df.shape[0]} invalid rows"
            )
            return df

        # Detect string labels (positive, negative, neutral)
        string_sentiment_vals = {"positive", "negative", "neutral"}
        if col_vals.isin(string_sentiment_vals).sum() > len(df) * 0.5:
            before       = df.shape[0]
            df            = df[col_vals.isin(string_sentiment_vals)]
            df[target_col] = col_vals[df.index]
            logger.info(
                f"String sentiment labels detected | "
                f"Removed {before - df.shape[0]} invalid rows"
            )
            return df

        # Unknown format — log unique values and keep as-is
        logger.warning(
            f"Unknown label format in '{target_col}'. "
            f"Unique values (sample): {df[target_col].unique()[:10]}"
        )
        return df

    def _split_tabular(self, df: pd.DataFrame):
        """
        Split tabular data into train/test.
        Uses text column as X if available (for sentiment analysis).
        """
        target_col = self.data_config.get("target_column")
        text_col   = self.data_config.get("text_column")

        if target_col not in df.columns:
            raise ValueError(
                f"Target column '{target_col}' not found. "
                f"Available columns: {list(df.columns)}"
            )

        # Use text column as features if available (sentiment analysis)
        if text_col and text_col in df.columns:
            X = df[text_col]
            logger.info(f"Using text column '{text_col}' as features")
        else:
            X = df.drop(columns=[target_col])
            logger.info(f"Using all columns except '{target_col}' as features")

        y = df[target_col]

        X_train, X_test, y_train, y_test = train_test_split(
            X, y,
            test_size    = self.test_size,
            random_state = self.random_state,
            stratify     = y
        )

        logger.info(f"Tabular split → Train: {len(X_train)} | Test: {len(X_test)}")
        logger.info(f"Class distribution (train):\n{y_train.value_counts().to_string()}")
        return X_train, X_test, y_train, y_test

    # ══════════════════════════════════════════════════════════════
    # IMAGE
    # ══════════════════════════════════════════════════════════════

    def _clean_images(self, data: list) -> list:
        """Remove None/corrupt images from list."""
        before  = len(data)
        cleaned = [d for d in data if d.get("image") is not None]
        logger.info(f"Images cleaned: {before} → {len(cleaned)}")
        return cleaned

    def _split_images(self, data: list):
        """Split image data into train/test sets."""
        images = np.array([d["image"] for d in data])
        labels = np.array([d["label"] for d in data])

        X_train, X_test, y_train, y_test = train_test_split(
            images, labels,
            test_size    = self.test_size,
            random_state = self.random_state,
            stratify     = labels
        )

        # Normalize pixel values to [0, 1]
        X_train = X_train.astype("float32") / 255.0
        X_test  = X_test.astype("float32") / 255.0

        # Flatten for sklearn models
        X_train_flat = X_train.reshape(len(X_train), -1)
        X_test_flat  = X_test.reshape(len(X_test), -1)

        logger.info(f"Image split → Train: {len(X_train)} | Test: {len(X_test)}")
        logger.info(f"Feature shape after flatten: {X_train_flat.shape}")
        return X_train_flat, X_test_flat, y_train, y_test

    # ══════════════════════════════════════════════════════════════
    # TEXT
    # ══════════════════════════════════════════════════════════════

    def _clean_text(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean text data."""
        initial  = df.shape[0]
        text_col = self.data_config.get("text_column")

        if not text_col or text_col not in df.columns:
            raise ValueError(
                f"Text column '{text_col}' not found. "
                f"Available: {list(df.columns)}"
            )

        df = df.dropna(subset=[text_col])
        df[text_col] = df[text_col].astype(str).apply(self._clean_text_string)
        df = df[df[text_col].str.len() > 0]

        logger.info(f"Text cleaned: {initial} → {df.shape[0]} rows")
        return df

    def _split_text(self, df: pd.DataFrame):
        """Split text data into train/test sets."""
        text_col   = self.data_config.get("text_column")
        target_col = self.data_config.get("target_column")

        if text_col not in df.columns:
            raise ValueError(
                f"Text column '{text_col}' not found. "
                f"Available: {list(df.columns)}"
            )
        if target_col not in df.columns:
            raise ValueError(
                f"Target column '{target_col}' not found. "
                f"Available: {list(df.columns)}"
            )

        X_train, X_test, y_train, y_test = train_test_split(
            df[text_col],
            df[target_col],
            test_size    = self.test_size,
            random_state = self.random_state,
            stratify     = df[target_col]
        )

        logger.info(f"Text split → Train: {len(X_train)} | Test: {len(X_test)}")
        return X_train, X_test, y_train, y_test

    # ══════════════════════════════════════════════════════════════
    # HELPERS
    # ══════════════════════════════════════════════════════════════

    def _clean_text_string(self, text: str) -> str:
        """
        Clean a single text string.
        - Lowercase
        - Remove URLs
        - Remove HTML tags
        - Remove special characters
        - Remove extra whitespace
        """
        if not isinstance(text, str) or text.strip() == "":
            return ""

        text = text.lower()
        text = re.sub(r"http\S+|www\S+|https\S+", "", text)   # Remove URLs
        text = re.sub(r"<.*?>",                   "", text)    # Remove HTML tags
        text = re.sub(r"@\w+",                    "", text)    # Remove mentions
        text = re.sub(r"#\w+",                    "", text)    # Remove hashtags
        text = re.sub(r"[^a-zA-Z\s]",             "", text)    # Keep only letters
        text = re.sub(r"\s+",                     " ", text)   # Remove extra spaces
        text = text.strip()

        return text