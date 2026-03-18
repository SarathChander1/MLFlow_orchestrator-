import argparse
import logging
from pipelines.training_pipeline import run_training_pipeline
from pipelines.inference_pipeline import run_inference

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)


def main():
    parser = argparse.ArgumentParser(description="MLFlow Orchestrator")
    parser.add_argument(
        "--mode",
        choices=["train", "infer"],
        required=True,
        help="train or infer"
    )
    parser.add_argument(
        "--config",
        type=str,
        default="configs/config.yaml",
        help="Path to config YAML"
    )
    parser.add_argument(
        "--input",
        type=str,
        default=None,
        help="Input for inference: file path (image/text) or feature string (tabular)"
    )

    args = parser.parse_args()

    print("\n" + "=" * 60)
    print("        MLFlow Orchestrator — Multi-Modal")
    print("=" * 60)

    if args.mode == "train":
        model, run_id, metrics = run_training_pipeline(config_path=args.config)
        print("\n📊 Final Metrics:")
        for k, v in metrics.items():
            print(f"   {k}: {v:.4f}")
        print(f"\n🔗 Run ID : {run_id}")
        print("🖥️  UI     : mlflow ui --backend-store-uri mlruns")

    elif args.mode == "infer":
        result = run_inference(args.input, config_path=args.config)
        print(f"\n🔮 Prediction : {result['predictions']}")
        if result.get("probabilities"):
            print(f"📈 Probability: {result['probabilities']}")


if __name__ == "__main__":
    main()