from pathlib import Path

import numpy as np
import pandas as pd


def create_dataframe(n_dates=100, n_symbols=50, n_cols=5, seed=42):
    rng = np.random.default_rng(seed)

    dates = pd.date_range("2020-01-01", periods=n_dates, freq="D")
    symbols = [f"SYM{i:04d}" for i in range(n_symbols)]

    index = pd.MultiIndex.from_product([dates, symbols], names=["date", "symbol"])
    data = rng.normal(size=(len(index), n_cols))

    df = pd.DataFrame(data, index=index, columns=[f"value_{i}" for i in range(n_cols)])

    keep_mask = rng.random(len(df)) > 0.10
    return df[keep_mask].sort_index()


def main():
    df = create_dataframe()

    output_dir = Path("data")
    output_dir.mkdir(exist_ok=True)

    # 1. single binary file
    df.to_parquet(output_dir / "full_dataframe.parquet")

    # 2. sharded by date
    date_dir = output_dir / "by_date"
    date_dir.mkdir(exist_ok=True)

    for date, group in df.groupby(level="date"):
        filename = date.strftime("%Y-%m-%d") + ".parquet"
        group.to_parquet(date_dir / filename)

    # 3. sharded by symbol
    symbol_dir = output_dir / "by_symbol"
    symbol_dir.mkdir(exist_ok=True)

    for symbol, group in df.groupby(level="symbol"):
        group.to_parquet(symbol_dir / f"{symbol}.parquet")

    print("Stored dataframe successfully.")
    print(f"Rows: {len(df)}")
    print(f"Single file: {output_dir / 'full_dataframe.parquet'}")
    print(f"Date shards: {len(list(date_dir.glob('*.parquet')))}")
    print(f"Symbol shards: {len(list(symbol_dir.glob('*.parquet')))}")


if __name__ == "__main__":
    main()
