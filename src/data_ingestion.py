import os
import json
import logging
import numpy as np
import pandas as pd
import mlflow
from PIL import Image

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)
logger = logging.getLogger(__name__)


class DataIngestion:
    def __init__(self, config: dict):
        """
        Initialize DataIngestion — supports tabular, image, and text data.

        Args:
            config (dict): Full config dictionary from config.yaml
        """
        self.data_type = config["data"]["type"]
        self.data_config = config["data"][self.data_type]
        self.raw_path = self.data_config["raw_path"]

    # ── Public Entry Point ─────────────────────────────────────────
    def load_data(self):
        """
        Load data based on the configured data type.

        Returns:
            pd.DataFrame  → for tabular
            list of dicts → for image  [{"image": np.array, "label": str}]
            pd.DataFrame  → for text
        """
        logger.info(f"Loading data type: '{self.data_type}' from: {self.raw_path}")

        loaders = {
            "tabular": self._load_tabular,
            "image":   self._load_images,
            "text":    self._load_text,
        }

        if self.data_type not in loaders:
            raise ValueError(
                f"Unsupported data type: '{self.data_type}'. "
                f"Supported: {list(loaders.keys())}"
            )

        data = loaders[self.data_type]()
        logger.info(f"Data loaded successfully ✅")
        return data

    # ── Tabular Loader ─────────────────────────────────────────────

    def _load_tabular(self) -> pd.DataFrame:
        # If raw_path is a folder, find the correct file
        if os.path.isdir(self.raw_path):
            supported_formats = self.data_config.get(
                "supported_formats", [".csv", ".xlsx", ".json"]
            )
            all_files = os.listdir(self.raw_path)
            logger.info(f"Files found in folder: {all_files}")

            matched_files = [
                f for f in all_files
                if os.path.splitext(f)[1].lower() in supported_formats
            ]

            if not matched_files:
                raise FileNotFoundError(
                    f"No supported files {supported_formats} found in: {self.raw_path}\n"
                    f"Files present: {all_files}"
                )

            # Check if specific filename is set in config
            specified_file = self.data_config.get("filename")
            if specified_file:
                if specified_file in all_files:
                    selected = specified_file
                    logger.info(f"Using config-specified file: {selected}")
                else:
                    raise FileNotFoundError(
                        f"Specified file '{specified_file}' not found in {self.raw_path}\n"
                        f"Available files: {all_files}"
                    )
            else:
                # Default: pick largest file (most likely the training data)
                selected = max(
                    matched_files,
                    key=lambda f: os.path.getsize(os.path.join(self.raw_path, f))
                )
                logger.info(f"Auto-selected largest file: {selected}")

            self.raw_path = os.path.join(self.raw_path, selected)

        if not os.path.exists(self.raw_path):
            raise FileNotFoundError(f"File not found: {self.raw_path}")

        ext = os.path.splitext(self.raw_path)[1].lower()
        logger.info(f"Loading: {self.raw_path}")

        if ext == ".csv":
            df = self._read_csv_safe(self.raw_path)
        elif ext in [".xlsx", ".xls"]:
            df = pd.read_excel(self.raw_path)
        elif ext == ".json":
            df = pd.read_json(self.raw_path)
        else:
            raise ValueError(f"Unsupported format: '{ext}'")

        logger.info(f"Loaded: {df.shape[0]} rows, {df.shape[1]} cols")
        logger.info(f"Columns: {list(df.columns)}")
        return df


    # ...existing code...

    def _read_csv_safe(self, path: str) -> pd.DataFrame:
        """
        Try multiple encodings until one works.
        Also handles CSVs with no header row.
        """
        encodings    = ["utf-8", "cp1252", "latin-1", "iso-8859-1"]
        has_header   = self.data_config.get("has_header", True)
        column_names = self.data_config.get("column_names", None)
        header       = 0 if has_header else None

        for enc in encodings:
            try:
                if not has_header and column_names:
                    df = pd.read_csv(
                        path,
                        encoding=enc,
                        header=header,
                        names=column_names,
                        dtype=str,          # read all as string to avoid mixed types
                        low_memory=False
                    )
                else:
                    df = pd.read_csv(
                        path,
                        encoding=enc,
                        header=header,
                        dtype=str,          # read all as string to avoid mixed types
                        low_memory=False
                    )

                logger.info(f"Successfully read CSV with encoding: '{enc}'")
                return df

            except UnicodeDecodeError:
                logger.warning(f"Encoding '{enc}' failed, trying next...")
            except Exception as e:
                logger.warning(f"Failed with '{enc}': {e}, trying next...")

        raise ValueError(
            f"Could not read CSV with any of: {encodings}\n"
            f"File: {path}"
        )

# ...existing code...



    # ── Image Loader ───────────────────────────────────────────────
    def _load_images(self) -> list:
        """
        Load images from a folder structure:
        data/raw/images/
            ├── class_1/
            │     ├── img1.jpg
            │     └── img2.jpg
            └── class_2/
                  ├── img3.jpg
                  └── img4.jpg
        """
        if not os.path.exists(self.raw_path):
            raise FileNotFoundError(f"Image folder not found: {self.raw_path}")

        supported = self.data_config.get("supported_formats", [".jpg", ".png"])
        image_size = tuple(self.data_config.get("image_size", [224, 224]))
        color_mode = self.data_config.get("color_mode", "RGB")

        data = []
        # Each subfolder = one class label
        for label in os.listdir(self.raw_path):
            label_path = os.path.join(self.raw_path, label)
            if not os.path.isdir(label_path):
                continue

            for fname in os.listdir(label_path):
                ext = os.path.splitext(fname)[1].lower()
                if ext not in supported:
                    continue

                img_path = os.path.join(label_path, fname)
                img = Image.open(img_path).convert(color_mode)
                img = img.resize(image_size)
                img_array = np.array(img)

                data.append({
                    "image": img_array,
                    "label": label,
                    "path": img_path
                })

        logger.info(f"Loaded {len(data)} images across {len(set(d['label'] for d in data))} classes")
        return data

    # ── Text Loader ────────────────────────────────────────────────
    def _load_text(self) -> pd.DataFrame:
        if not os.path.exists(self.raw_path):
            raise FileNotFoundError(f"Text file not found: {self.raw_path}")

        ext = os.path.splitext(self.raw_path)[1].lower()

        if ext == ".json":
            with open(self.raw_path, "r", encoding="utf-8") as f:
                records = json.load(f)
            df = pd.DataFrame(records)
        elif ext == ".csv":
            df = pd.read_csv(self.raw_path)
        elif ext == ".txt":
            with open(self.raw_path, "r", encoding="utf-8") as f:
                lines = f.readlines()
            df = pd.DataFrame({"text": lines})
        else:
            raise ValueError(f"Unsupported text format: {ext}")

        logger.info(f"Text data: {df.shape[0]} records, {df.shape[1]} cols")
        return df

    # ── Validation ─────────────────────────────────────────────────
    def validate_data(self, data) -> bool:
        """Validate loaded data regardless of type."""
        if data is None:
            raise ValueError("Data is None")

        if self.data_type == "tabular":
            if isinstance(data, pd.DataFrame) and data.empty:
                raise ValueError("Tabular dataset is empty")

        elif self.data_type == "image":
            if not isinstance(data, list) or len(data) == 0:
                raise ValueError("No images loaded")

        elif self.data_type == "text":
            if isinstance(data, pd.DataFrame) and data.empty:
                raise ValueError("Text dataset is empty")

        logger.info(f"Validation passed for data type: '{self.data_type}' ✅")
        return True

    # ── MLflow Logging ─────────────────────────────────────────────
    def log_data_info_to_mlflow(self, data):
        """Log data statistics to MLflow."""
        try:
            mlflow.log_param("data_type", self.data_type)
            mlflow.log_param("raw_path", self.raw_path)

            if self.data_type == "tabular" and isinstance(data, pd.DataFrame):
                mlflow.log_param("num_rows", data.shape[0])
                mlflow.log_param("num_columns", data.shape[1])

            elif self.data_type == "image" and isinstance(data, list):
                mlflow.log_param("num_images", len(data))
                mlflow.log_param("num_classes", len(set(d["label"] for d in data)))

            elif self.data_type == "text" and isinstance(data, pd.DataFrame):
                mlflow.log_param("num_records", data.shape[0])

            logger.info("Data info logged to MLflow ✅")
        except Exception as e:
            logger.warning(f"Could not log to MLflow: {e}")

    def get_data_summary(self, data) -> dict:
        """Return a summary dict based on data type."""
        if self.data_type == "tabular":
            return {
                "type": "tabular",
                "num_rows": data.shape[0],
                "num_columns": data.shape[1],
                "columns": list(data.columns),
                "missing_values": data.isnull().sum().to_dict(),
            }
        elif self.data_type == "image":
            labels = [d["label"] for d in data]
            return {
                "type": "image",
                "num_images": len(data),
                "classes": list(set(labels)),
                "image_shape": data[0]["image"].shape if data else None,
            }
        elif self.data_type == "text":
            return {
                "type": "text",
                "num_records": data.shape[0],
                "columns": list(data.columns),
            }


# ── Quick test ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    mock_config = {
        "data": {
            "type": "tabular",
            "tabular": {
                "raw_path": "data/raw/tabular/dataset.csv",
                "processed_path": "data/processed/tabular/cleaned.csv",
                "target_column": "target",
                "test_size": 0.2,
                "random_state": 42
            }
        }
    }

    ingestion = DataIngestion(mock_config)
    try:
        data = ingestion.load_data()
        ingestion.validate_data(data)
        print(ingestion.get_data_summary(data))
    except FileNotFoundError as e:
        print(f"❌ {e}")