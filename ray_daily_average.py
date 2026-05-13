import contexttimer
import numpy as np
import pandas as pd
import ray


def create_dataframe(n_dates=300, n_symbols=500, n_cols=5, seed=42):
    rng = np.random.default_rng(seed)

    dates = pd.date_range("2020-01-01", periods=n_dates, freq="D")
    symbols = [f"SYM{i:04d}" for i in range(n_symbols)]

    index = pd.MultiIndex.from_product([dates, symbols], names=["date", "symbol"])
    data = rng.normal(size=(len(index), n_cols))

    df = pd.DataFrame(data, index=index, columns=[f"value_{i}" for i in range(n_cols)])

    keep_mask = rng.random(len(df)) > 0.10
    return df[keep_mask].sort_index()


@ray.remote
def daily_average_for_one_day(date, group):
    avg = group.mean(numeric_only=True)
    avg.name = date
    return avg


def ray_daily_average(df):
    groups = list(df.groupby(level="date"))

    futures = [
        daily_average_for_one_day.remote(date, group)
        for date, group in groups
    ]

    results = ray.get(futures)
    return pd.DataFrame(results)


def main():
    ray.init(ignore_reinit_error=True)

    df = create_dataframe()
    print(f"DataFrame shape: {df.shape}")

    with contexttimer.Timer() as t:
        result = ray_daily_average(df)

    print(f"ray local cluster: {t.elapsed:.6f} seconds, shape={result.shape}")

    ray.shutdown()


if __name__ == "__main__":
    main()
