import logging
import mlflow
import mlflow.sklearn
from mlflow.tracking import MlflowClient

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)
logger = logging.getLogger(__name__)


class ModelRegistry:
    def __init__(self, config: dict):
        """
        Initialize ModelRegistry with config.

        Args:
            config (dict): Configuration dictionary loaded from config.yaml
        """
        self.tracking_uri = config["mlflow"]["tracking_uri"]
        self.model_name = config["mlflow"]["model_name"]
        mlflow.set_tracking_uri(self.tracking_uri)
        self.client = MlflowClient()

    def register(self, run_id: str) -> str:
        """
        Register a trained model from a run to the MLflow Model Registry.

        Args:
            run_id (str): MLflow run ID containing the model artifact

        Returns:
            str: Registered model version number
        """
        model_uri = f"runs:/{run_id}/model"
        logger.info(f"Registering model from run: {run_id}")

        result = mlflow.register_model(
            model_uri=model_uri,
            name=self.model_name
        )

        version = result.version
        logger.info(f"Model registered: '{self.model_name}' → Version {version} ✅")
        return version

    def promote_to_staging(self, version: str):
        """
        Promote a model version to Staging.

        Args:
            version (str): Version number to promote
        """
        self.client.transition_model_version_stage(
            name=self.model_name,
            version=version,
            stage="Staging"
        )
        logger.info(f"Model '{self.model_name}' v{version} → Staging ✅")

    def promote_to_production(self, version: str):
        """
        Promote a model version to Production.

        Args:
            version (str): Version number to promote
        """
        self.client.transition_model_version_stage(
            name=self.model_name,
            version=version,
            stage="Production"
        )
        logger.info(f"Model '{self.model_name}' v{version} → Production ✅")

    def load_production_model(self):
        """
        Load the current Production model from the registry.

        Returns:
            Loaded MLflow sklearn model

        Raises:
            Exception: If no production model is found
        """
        model_uri = f"models:/{self.model_name}/Production"
        logger.info(f"Loading production model: {model_uri}")

        try:
            model = mlflow.sklearn.load_model(model_uri)
            logger.info(f"Production model loaded ✅")
            return model
        except Exception as e:
            raise RuntimeError(
                f"Could not load production model '{self.model_name}'. "
                f"Make sure a model has been promoted to Production.\nError: {e}"
            )

    def list_versions(self) -> list:
        """
        List all registered versions of the model.

        Returns:
            list: All model versions with their stages
        """
        versions = self.client.search_model_versions(f"name='{self.model_name}'")
        version_info = [
            {
                "version": v.version,
                "stage": v.current_stage,
                "run_id": v.run_id,
                "status": v.status
            }
            for v in versions
        ]
        logger.info(f"Registered versions for '{self.model_name}': {version_info}")
        return version_info

    def get_latest_version(self, stage: str = "Staging") -> str:
        """
        Get the latest version of the model at a given stage.

        Args:
            stage (str): Stage name - 'Staging' or 'Production'

        Returns:
            str: Latest version number at the given stage
        """
        versions = self.client.get_latest_versions(self.model_name, stages=[stage])
        if not versions:
            raise ValueError(
                f"No model found in stage '{stage}' for '{self.model_name}'"
            )
        latest = versions[0].version
        logger.info(f"Latest '{stage}' version: {latest}")
        return latest