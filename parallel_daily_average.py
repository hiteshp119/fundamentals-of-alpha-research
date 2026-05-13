from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

import contexttimer
import numpy as np
import pandas as pd


def create_dataframe(n_dates=300, n_symbols=500, n_cols=5, seed=42):
    rng = np.random.default_rng(seed)

    dates = pd.date_range("2020-01-01", periods=n_dates, freq="D")
    symbols = [f"SYM{i:04d}" for i in range(n_symbols)]

    index = pd.MultiIndex.from_product([dates, symbols], names=["date", "symbol"])
    data = rng.normal(size=(len(index), n_cols))

    df = pd.DataFrame(data, index=index, columns=[f"value_{i}" for i in range(n_cols)])

    keep_mask = rng.random(len(df)) > 0.10
    return df[keep_mask].sort_index()


def daily_average_for_one_day(item):
    date, group = item
    avg = group.mean(numeric_only=True)
    avg.name = date
    return avg


def serial_daily_average(df):
    results = []
    for item in df.groupby(level="date"):
        results.append(daily_average_for_one_day(item))
    return pd.DataFrame(results)


def threaded_daily_average(df, max_workers=4):
    groups = list(df.groupby(level="date"))

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        results = list(executor.map(daily_average_for_one_day, groups))

    return pd.DataFrame(results)


def multiprocessing_daily_average(df, max_workers=4):
    groups = list(df.groupby(level="date"))

    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        results = list(executor.map(daily_average_for_one_day, groups))

    return pd.DataFrame(results)


def benchmark(name, func, df):
    with contexttimer.Timer() as t:
        result = func(df)
    print(f"{name}: {t.elapsed:.6f} seconds, shape={result.shape}")
    return result


def main():
    df = create_dataframe()
    print(f"DataFrame shape: {df.shape}")

    benchmark("serial", serial_daily_average, df)
    benchmark("multithreading", threaded_daily_average, df)
    benchmark("multiprocessing", multiprocessing_daily_average, df)


if __name__ == "__main__":
    main()
