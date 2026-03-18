# MLFlow Orchestrator — Multi-Modal ML Pipeline

A comprehensive, production-ready MLFlow-based orchestrator for training, evaluating, and registering machine learning models across tabular, image, and text data types. Features full model lifecycle management with MLflow integration, automatic feature engineering, and modular pipeline architecture.

---

## 📋 Features

✅ **Multi-Modal Support**: Train on tabular, image, or text data  
✅ **Automated Feature Engineering**: TF-IDF for text, image flattening, feature scaling  
✅ **MLflow Integration**: Track runs, log metrics, and manage model registry  
✅ **Model Registry**: Automatic model registration, versioning, and staging/production promotion  
✅ **Comprehensive Testing**: Unit and integration tests included  
✅ **Production-Ready**: Error handling, validation, logging  
✅ **Inference Pipeline**: Load production models and make predictions  
✅ **CLI Interface**: Easy command-line access to training and inference

---

## 📁 Project Structure

```
MLFlow_Orchestrator/
├── main.py                          # Entry point (train/infer)
├── requirements.txt                 # Python dependencies
├── configs/
│   └── config.yaml                 # Configuration for data, models, MLflow
├── data/
│   ├── raw/                        # Raw data (not versioned)
│   │   ├── Tabular/
│   │   ├── Image/
│   │   └── Text/
│   └── processed/                  # Cleaned/processed data
├── src/                            # Core modules
│   ├── data_ingestion.py           # Load data (tabular/image/text)
│   ├── data_preprocessing.py       # Clean, split, validate data
│   ├── feature_engineering.py      # TF-IDF, scaling, encoding
│   ├── model_training.py           # Train ML models
│   ├── model_evaluation.py         # Evaluate and log metrics
│   └── model_registry.py           # MLflow model registry
├── pipelines/
│   ├── training_pipeline.py        # Orchestrate full training workflow
│   └── inference_pipeline.py       # Load production model & predict
├── tests/
│   └── test_pipeline.py            # Comprehensive test suite
├── notebooks/
│   └── exploration.ipynb           # Data exploration notebook
└── mlruns/                         # MLflow runs (output)
```

---

## 🚀 Quick Start

### 1. Installation

```bash
# Clone/navigate to project
cd MLFlow_Orchestrator

# Install dependencies
pip install -r requirements.txt

# (Optional) Create a virtual environment first
python -m venv venv
source venv/Scripts/activate  # Windows
```

### 2. Prepare Data

Place your data in the appropriate folder:

- **Tabular**: `data/raw/Tabular/*.csv`
- **Image**: `data/raw/Image/class1/, data/raw/Image/class2/, ...`
- **Text**: `data/raw/Text/*.json`

### 3. Configure Settings

Edit `configs/config.yaml`:

```yaml
data:
  type: "tabular" # or "image" or "text"
  tabular:
    filename: "your_data.csv"
    target_column: "sentiment"
    text_column: "text"

model:
  tabular:
    type: "RandomForest"
    hyperparameters:
      n_estimators: 100
      max_depth: 5
```

### 4. Train a Model

```bash
python main.py --mode train --config configs/config.yaml
```

**Output:**

- Trained model logged to MLflow
- Metrics printed to console
- Model registered in MLflow Registry (if accuracy > threshold)

### 5. View MLflow Dashboard

```bash
mlflow ui --backend-store-uri mlruns
```

Open browser → `http://localhost:5000`

### 6. Run Inference

```bash
# Tabular (text input)
python main.py --mode infer --input "This movie is amazing!"

# Image (file path)
python main.py --mode infer --input "path/to/image.jpg"

# Text (file path)
python main.py --mode infer --input "path/to/text.txt"
```

---

## 📊 Workflow

### Training Pipeline

```
Data Ingestion → Preprocessing → Feature Engineering → Training →
Evaluation → Registration (if threshold met) → MLflow Registry
```

### Inference Pipeline

```
Load Production Model → Prepare Input → Predict → Decode Labels → Result
```

---

## 🔧 Configuration

### Data Types

#### Tabular

- Format: CSV, XLSX, JSON
- Features: Automatic encoding, scaling, TF-IDF for text columns
- Config keys: `raw_path`, `target_column`, `text_column`

#### Image

- Format: JPG, PNG, BMP
- Structure: `data/raw/Image/class_1/img1.jpg`, `data/raw/Image/class_2/img2.jpg`
- Features: Resize to fixed size, normalize, flatten for sklearn
- Config keys: `image_size`, `color_mode`

#### Text

- Format: JSON, CSV, TXT
- Features: TF-IDF vectorization with n-grams
- Config keys: `text_column`, `max_features`, `ngram_range`

### Models

**Tabular**: RandomForest, LogisticRegression, XGBoost, SVM  
**Image**: RandomForest, SVM, LogisticRegression  
**Text**: RandomForest, SVM, LogisticRegression + TF-IDF

---

## 🧪 Testing

Run the comprehensive test suite:

```bash
pytest tests/test_pipeline.py -v
```

Tests cover:

- Data cleaning and splitting
- Feature engineering (encoding, scaling, TF-IDF)
- Model building and training
- Metrics computation
- End-to-end pipeline integration

---

## 📦 Components

### DataIngestion

```python
ingestion = DataIngestion(config)
data = ingestion.load_data()
```

Loads data based on type, validates, provides summaries.

### DataPreprocessor

```python
preprocessor = DataPreprocessor(config)
data = preprocessor.clean(data)
X_train, X_test, y_train, y_test = preprocessor.split(data)
```

Cleans, deduplicates, handles missing values, splits train/test.

### FeatureEngineer

```python
engineer = FeatureEngineer(config)
y_train, y_test = engineer.encode_labels(y_train, y_test)
X_train, X_test = engineer.transform(X_train, X_test)
```

Encodes labels, applies TF-IDF, scaling, image flattening.

### ModelTrainer

```python
trainer = ModelTrainer(config)
model, run_id = trainer.train(X_train, y_train)
```

Builds, trains, logs model to MLflow.

### ModelEvaluator

```python
evaluator = ModelEvaluator(config)
metrics = evaluator.evaluate(model, X_test, y_test, run_id)
```

Computes metrics, logs confusion matrix, checks thresholds.

### ModelRegistry

```python
registry = ModelRegistry(config)
version = registry.register(run_id)
registry.promote_to_production(version)
model = registry.load_production_model()
```

Manages model versions, staging, production promotion.

---

## 🎯 Example: Sentiment Analysis

**Task**: Classify tweets as positive/neutral/negative

**Steps**:

1. Set `data.type: "tabular"` in config
2. Set `data.tabular.filename: "training.1600000.processed.noemoticon.csv"`
3. Set `model.tabular.type: "RandomForest"`
4. Run: `python main.py --mode train`
5. View dashboard: `mlflow ui --backend-store-uri mlruns`
6. Infer: `python main.py --mode infer --input "I love this!"`

---

## 🔐 MLflow Configuration

Models are automatically:

- ✅ Logged to runs
- ✅ Registered with versions
- ✅ Moved to "Staging" (if accuracy ≥ threshold)
- ✅ Available for promotion to "Production"

Default tracking URI: `mlruns/` (local directory)

---

## 📈 Supported Metrics

- **Accuracy**: Overall prediction correctness
- **Precision**: True positives vs all positive predictions
- **Recall**: True positives vs all actual positives
- **F1-Score**: Harmonic mean of precision and recall
- **Confusion Matrix**: Visualization of prediction patterns

---

## ⚙️ Hyperparameter Tuning

Edit `configs/config.yaml`:

```yaml
model:
  tabular:
    type: "XGBoost"
    hyperparameters:
      n_estimators: 200
      max_depth: 8
      learning_rate: 0.1
      random_state: 42
```

Changes take effect on next training run.

---

## 🐛 Troubleshooting

### Issue: "No supported files found"

**Solution**: Ensure files are in correct folder with correct extension.

### Issue: "Model not found in Production stage"

**Solution**: Run training first, check if accuracy meets threshold.

### Issue: "CSV encoding error"

**Solution**: Module auto-tries UTF-8, CP1252, Latin-1. Check file encoding.

### Issue: "No columns found"

**Solution**: Update `column_names` in config if CSV has no header.

---

## 📝 Notes

- All logs are saved to console and MLflow UI
- Processed data is saved in `data/processed/`
- MLflow runs are stored in `mlruns/`
- Confusion matrices and artifacts are logged automatically
- Label encoding handles string ("positive"/"negative") and numeric (0/2/4) formats

---

## 🤝 Contributing

To extend this project:

1. Add new data types in `src/data_ingestion.py`
2. Add new models in `src/model_training.py`
3. Add custom metrics in `src/model_evaluation.py`
4. Update `config.yaml` schema

---

## 📄 License

This project is open-source and available for educational and commercial use.

---

## 📧 Support

For issues, suggestions, or questions, refer to the inline documentation and test files for usage examples.

---

**Built with MLflow 2.13.0 | Scikit-Learn 1.5.0 | XGBoost 2.0.3**
