import pandas as pd
import json
import statsmodels.formula.api as smf
from app.descriptive import load_data
from pathlib import Path

# -----統計解析-----

def run_regression(df, y="blood_loss", covariates=None):
    if covariates is None:
        covariates = ["age", "wt", "para", "week", "deliver_way", "baby_weight"]

    df = df[[y] + covariates].dropna()

# 単回帰分析
    single_regres = {}
    for x in covariates:
        formula = f"{y} ~ {x}"
        model = smf.ols(formula, data=df).fit()
        single_regres[x] = model.summary2().tables[1].to_dict()

# 重回帰分析
    formula = f"{y} ~ " + " + ".join(covariates)
    multi_model = smf.ols(formula, data=df).fit()
    multi_regres = multi_model.summary2().tables[1].to_dict()

    result = {
        "single_regression": single_regres,
        "multiple_regression": multi_regres,
        "adj_r2": multi_model.rsquared_adj,
        "n_obs": int(multi_model.nobs)
            }
            
    return result

    
if __name__ == "__main__":
    BASE = Path(__file__).resolve().parents[1]
    data_path = BASE / "data" / "delivery_data.csv"
    out_dir = BASE / "outputs"
    out_dir.mkdir(exist_ok=True)

    df = pd.read_csv(data_path)
    result = run_regression(df)

    (out_dir / "stats.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False)
    )