"""Do predicted probabilities match how often floods were recorded?"""
import pandas as pd
from . import config, dataset, predict


def summarise(preds):
    rows = []
    for split in ("validation", "historical_test", "historical_separate"):
        d = preds[(preds.period == split) & preds.flood_recorded.notna()]
        for level in ("Low", "Moderate", "High", "Critical"):
            g = d[d.risk_level == level]
            rows.append({"period": split, "band": level, "rows": len(g),
                         "mean_predicted": round(float(g.probability.mean()), 3) if len(g) else None,
                         "share_recorded": round(float(g.flood_recorded.mean()), 3) if len(g) else None})
    return rows


def main():
    rows = summarise(predict.predictions())
    text = ("# Calibration by risk band\n\nCompare mean_predicted with share_recorded. Bands were fixed before this "
            "check. Overlapping monthly windows mean rows are not independent.\n\n"
            + dataset.table(pd.DataFrame(rows).fillna("n/a")) + "\n")
    (config.DOCS / "calibration.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
