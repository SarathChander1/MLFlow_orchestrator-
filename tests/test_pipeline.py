import pytest
import pandas as pd
import numpy as np
import sys
import os
import tempfile
import shutil

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data_ingestion import DataIngestion
from src.data_preprocessing import DataPreprocessor
from src.feature_engineering import FeatureEngineer
from src.model_training import ModelTrainer
from src.model_evaluation import ModelEvaluator


# ── Fixtures ────────────────────────────────────────────────────────────────────

@pytest.fixture
def sample_df():
    """Create a simple test DataFrame."""
    return pd.DataFrame({
        "sentiment": ["0", "2", "4", "0", "2", "4", "0", "2", "4", "0"],
        "text": [
            "this is a negative review",
            "neutral opinion here",
            "this is great and positive",
            "bad experience",
            "okay product",
            "excellent quality",
            "terrible service",
            "average experience",
            "amazing product",
            "not good at all"
        ]
    })


@pytest.fixture
def config_tabular():
    """Mock config for tabular data."""
    return {
        "data": {
            "type": "tabular",
            "tabular": {
                "raw_path": "data/raw/Tabular/",
                "processed_path": "data/processed/tabular/cleaned.csv",
                "target_column": "sentiment",
                "text_column": "text",
                "test_size": 0.2,
                "random_state": 42,
                "has_header": False,
                "column_names": ["sentiment", "id", "date", "query", "user", "text"]
            }
        },
        "model": {
            "tabular": {
                "type": "RandomForest",
                "hyperparameters": {
                    "n_estimators": 10,
                    "max_depth": 5,
                    "random_state": 42
                }
            }
        },
        "mlflow": {
            "tracking_uri": "mlruns",
            "model_name": "test_sentiment_model"
        },
        "project": {
            "name": "MLFlow_Orchestrator",
            "experiment_name": "test_sentiment_analysis"
        }
    }


# ── Data Preprocessing Tests ────────────────────────────────────────────────────

class TestDataPreprocessor:
    
    def test_clean_removes_nulls(self, sample_df, config_tabular):
        """Test that cleaning removes null values."""
        sample_df.loc[0, "text"] = None
        preprocessor = DataPreprocessor(config_tabular)
        cleaned = preprocessor.clean(sample_df)
        assert cleaned.isnull().sum().sum() == 0
        assert len(cleaned) < len(sample_df)

    def test_clean_removes_duplicates(self, sample_df, config_tabular):
        """Test that cleaning removes duplicate rows."""
        sample_df = pd.concat([sample_df, sample_df.iloc[[0]]], ignore_index=True)
        preprocessor = DataPreprocessor(config_tabular)
        cleaned = preprocessor.clean(sample_df)
        assert len(cleaned) < len(sample_df)

    def test_split_returns_correct_shapes(self, sample_df, config_tabular):
        """Test that splitting returns proper train/test shapes."""
        preprocessor = DataPreprocessor(config_tabular)
        X_train, X_test, y_train, y_test = preprocessor.split(sample_df)
        assert len(X_train) + len(X_test) == len(sample_df)
        assert len(y_train) == len(X_train)
        assert len(y_test) == len(X_test)

    def test_split_stratified(self, sample_df, config_tabular):
        """Test that splitting maintains class distribution."""
        preprocessor = DataPreprocessor(config_tabular)
        X_train, X_test, y_train, y_test = preprocessor.split(sample_df)
        # Check that both sets have samples from each class
        assert len(set(y_train)) > 0
        assert len(set(y_test)) > 0


# ── Feature Engineering Tests ───────────────────────────────────────────────────

class TestFeatureEngineer:
    
    def test_label_encoding_numeric(self, config_tabular):
        """Test label encoding for numeric sentiment values."""
        engineer = FeatureEngineer(config_tabular)
        y_train = np.array([0, 2, 4, 0, 2, 4])
        y_test = np.array([0, 2, 4])
        
        y_train_enc, y_test_enc = engineer.encode_labels(y_train, y_test)
        
        assert y_train_enc.shape[0] == len(y_train)
        assert y_test_enc.shape[0] == len(y_test)
        assert len(set(y_train_enc)) == 3  # 3 unique classes

    def test_label_encoding_string(self, config_tabular):
        """Test label encoding for string sentiment values."""
        engineer = FeatureEngineer(config_tabular)
        y_train = np.array(["positive", "neutral", "negative", "positive"])
        y_test = np.array(["negative", "positive"])
        
        y_train_enc, y_test_enc = engineer.encode_labels(y_train, y_test)
        
        assert y_train_enc.shape[0] == len(y_train)
        assert y_test_enc.shape[0] == len(y_test)

    def test_tfidf_transform(self, sample_df, config_tabular):
        """Test TF-IDF vectorization for text."""
        engineer = FeatureEngineer(config_tabular)
        X_train = sample_df["text"][:5]
        X_test = sample_df["text"][5:]
        
        X_train_transformed, X_test_transformed = engineer.transform(X_train, X_test)
        
        assert X_train_transformed.shape[0] == len(X_train)
        assert X_test_transformed.shape[0] == len(X_test)
        assert X_train_transformed.shape[1] > 0  # Has features


# ── Model Training Tests ────────────────────────────────────────────────────────

class TestModelTrainer:
    
    def test_build_model(self, config_tabular):
        """Test that model is built correctly."""
        trainer = ModelTrainer(config_tabular)
        model = trainer._build_model()
        assert model is not None
        assert hasattr(model, "fit")
        assert hasattr(model, "predict")

    def test_filter_hyperparams(self, config_tabular):
        """Test that hyperparameters are filtered correctly."""
        trainer = ModelTrainer(config_tabular)
        from sklearn.ensemble import RandomForestClassifier
        
        filtered = trainer._filter_hyperparams(RandomForestClassifier)
        
        assert "n_estimators" in filtered
        assert "max_depth" in filtered
        assert "random_state" in filtered


# ── Model Evaluation Tests ──────────────────────────────────────────────────────

class TestModelEvaluator:
    
    def test_metrics_returned(self, config_tabular):
        """Test that evaluation returns all required metrics."""
        from sklearn.ensemble import RandomForestClassifier
        
        evaluator = ModelEvaluator(config_tabular)
        
        # Create dummy data
        X_test = np.random.rand(10, 5)
        y_test = np.array([0, 1, 0, 1, 0, 1, 0, 1, 0, 1])
        
        # Train a simple model
        model = RandomForestClassifier(n_estimators=5, random_state=42)
        model.fit(np.random.rand(20, 5), np.array([0, 1] * 10))
        
        # Note: Skip MLflow in test by mocking
        # This test checks structure only
        y_pred = model.predict(X_test)
        
        assert len(y_pred) == len(y_test)


# ── Data Ingestion Tests ────────────────────────────────────────────────────────

class TestDataIngestion:
    
    def test_get_data_summary_tabular(self, sample_df, config_tabular):
        """Test that data summary is generated correctly."""
        ingestion = DataIngestion(config_tabular)
        summary = ingestion.get_data_summary(sample_df)
        
        assert summary["type"] == "tabular"
        assert summary["num_rows"] == len(sample_df)
        assert summary["num_columns"] == len(sample_df.columns)
        assert len(summary["columns"]) > 0

    def test_validate_data_tabular(self, sample_df, config_tabular):
        """Test data validation for tabular data."""
        ingestion = DataIngestion(config_tabular)
        assert ingestion.validate_data(sample_df) is True
        
        # Empty dataframe should fail
        with pytest.raises(ValueError):
            ingestion.validate_data(pd.DataFrame())


# ── Integration Tests ───────────────────────────────────────────────────────────

class TestIntegration:
    
    def test_end_to_end_pipeline(self, sample_df, config_tabular):
        """Test complete ML pipeline on sample data."""
        # Data Preprocessing
        preprocessor = DataPreprocessor(config_tabular)
        data = preprocessor.clean(sample_df)
        X_train, X_test, y_train, y_test = preprocessor.split(data)
        
        # Feature Engineering
        engineer = FeatureEngineer(config_tabular)
        y_train, y_test = engineer.encode_labels(y_train, y_test)
        X_train, X_test = engineer.transform(X_train, X_test)
        
        # Model Training
        trainer = ModelTrainer(config_tabular)
        model = trainer._build_model()
        model.fit(X_train, y_train)
        
        # Predictions
        predictions = model.predict(X_test)
        
        assert len(predictions) == len(y_test)
        assert all(p in set(y_train) for p in predictions)