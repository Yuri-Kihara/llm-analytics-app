import pandas as pd
import json

def load_data(path="data/delivery_data.csv"):
    return pd.read_csv(path)


# ----- 分娩データ・基本的なデータ集計 -----

def run_descriptive(df: pd.DataFrame) -> dict:
    result = {}

    if "age" in df:
        result["mean_age"] = df["age"].mean()

    if "blood_loss" in df:
        result["mean_blood"] = df["blood_loss"].mean()
    
    if "deliver_way" in df:
        result["deliver_counts"] = df["deliver_way"].value_counts().to_dict()
        result["deliver_ratios"] = (df["deliver_way"].value_counts(normalize=True) * 100).round(2).to_dict()

        df["grouped_deliver_way"] = df["deliver_way"].replace({
            "eCS": "帝王切開",
            "CS": "帝王切開",
            "ND": "自然経膣",
            "VE": "吸引分娩"
        })
        result["blood_loss_by_way"] = df.groupby("grouped_deliver_way")["blood_loss"].mean().round(2).to_dict()
    
    if "week" in df:
        result["week_counts"] = df["week"].value_counts().sort_index().to_dict()

    if "baby_weight" in df:
        result["baby_weight_mean"] = df["baby_weight"].mean()
        result["baby_weight_desc"] = df["baby_weight"].describe().to_dict()
    
    return result


if __name__ == "__main__":
    from pathlib import Path

    BASE = Path(__file__).resolve().parents[1]
    data_path = BASE / "data" / "delivery_data.csv"
    out_dir = BASE / "outputs"
    out_dir.mkdir(exist_ok=True)

    df = pd.read_csv(data_path)
    result = run_descriptive(df)

    (out_dir / "descriptive.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False)
    )
