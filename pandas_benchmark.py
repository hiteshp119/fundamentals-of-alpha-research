import numpy as np
import pandas as pd
import contexttimer


def timer(name):
    def decorator(func):
        def wrapper(*args, **kwargs):
            with contexttimer.Timer() as t:
                result = func(*args, **kwargs)
            print(f"{name}: {t.elapsed:.6f} seconds")
            return result
        return wrapper
    return decorator


def create_dataframe(n_dates=500, n_symbols=500, n_cols=5, seed=42):
    rng = np.random.default_rng(seed)

    dates = pd.date_range("2020-01-01", periods=n_dates, freq="D")
    symbols = [f"SYM{i:04d}" for i in range(n_symbols)]

    index = pd.MultiIndex.from_product(
        [dates, symbols],
        names=["date", "symbol"]
    )

    data = rng.normal(size=(len(index), n_cols))
    df = pd.DataFrame(data, index=index, columns=[f"value_{i}" for i in range(n_cols)])

    # delete 10% of rows
    keep_mask = rng.random(len(df)) > 0.10
    df = df[keep_mask].sort_index()

    return df


@timer("forward fill using loop")
def ffill_loop(df):
    pieces = []
    for symbol in df.index.get_level_values("symbol").unique():
        part = df.xs(symbol, level="symbol").ffill()
        part["symbol"] = symbol
        pieces.append(part.reset_index().set_index(["date", "symbol"]))
    return pd.concat(pieces).sort_index()


@timer("forward fill using groupby")
def ffill_groupby(df):
    return df.groupby(level="symbol").ffill()


@timer("forward fill using unstack/ffill/stack")
def ffill_unstack_stack(df):
    wide = df.unstack("symbol")
    filled = wide.ffill()
    return filled.stack("symbol", future_stack=True).sort_index()


def main():
    df = create_dataframe()
    print(df.head())
    print(f"\nDataFrame shape after deleting 10% rows: {df.shape}\n")

    out1 = ffill_loop(df)
    out2 = ffill_groupby(df)
    out3 = ffill_unstack_stack(df)

    print("\nOutput shapes:")
    print("loop:", out1.shape)
    print("groupby:", out2.shape)
    print("unstack/stack:", out3.shape)


if __name__ == "__main__":
    main()
