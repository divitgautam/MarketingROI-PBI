# %% [markdown]
# # 03 · Forecast backtest (a diagnostic, not a forecast)
# Weekly paid revenue over the 51 complete ISO weeks. Three models (naive, drift, ETS with additive trend) are compared by a rolling-origin
# backtest: train on the first 26 weeks, forecast 4, move one week, repeat. The data are simulated with a set growth path, so a winning model
# describes the generator, not future returns. No forward forecast is published.
# %%
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from IPython.display import display
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from _setup import *
from data_io import *
d = facts()
w = complete_weeks(d[d.channel.isin(PAID)])
s = w.groupby("week_start").revenue.sum()
y = s.values.astype(float)
START, H = 26, 4
assert len(y) == 51


def ets(h, n):
    return ExponentialSmoothing(h, trend="add", initialization_method="estimated").fit().forecast(n)


MODELS = {"Naive (last week)": lambda h, n: np.repeat(h[-1], n),
          "Drift (last week + mean change)": lambda h, n: h[-1] + (h[-1] - h[0]) / (len(h) - 1) * np.arange(1, n + 1),
          "ETS, additive trend": ets}
folds = range(START, len(y) - H + 1)
err = {k: np.array([np.abs(y[i:i + H] - f(y[:i], H)) / y[i:i + H] for i in folds]) for k, f in MODELS.items()}
bt = pd.DataFrame({"model": list(err), "MAPE %": [100 * e.mean() for e in err.values()],
                   "folds": len(folds)}).sort_values("MAPE %").reset_index(drop=True)
display(bt.round(2))
best = bt.model.iloc[0]
print("best:", best, "| folds:", len(folds), "| weekly paid revenue mean", f"{y.mean():,.0f} TRY")
# %%
i = len(y) - H
fig, (a1, a2) = new_fig(h=4.6, ncols=2, gridspec_kw={"width_ratios": [1, 1.4]}, left=0.2)
bar_h(a1, list(bt.model), bt["MAPE %"].values, fmt=lambda v: f"{v:.1f}%")
a1.set_title(f"Mean absolute % error, {len(folds)} rolling folds, 4-week horizon")
a2.plot(s.index[:i], y[:i] / 1e3, color=GREY, lw=1.5, label="training weeks")
a2.plot(s.index[i:], y[i:] / 1e3, color=BRAND, marker="o", lw=2, label="actual, last 4 weeks")
for k, ls in zip(MODELS, ("--", ":", "-.")):
    a2.plot(s.index[i:], MODELS[k](y[:i], H) / 1e3, color=INK if k == best else MUTED, ls=ls, lw=1.6, label=k.split(" (")[0])
a2.set_ylim(0, y.max() / 1e3 * 1.15); a2.set_ylabel("Paid revenue per week, thousand TRY"); clean_axes(a2); month_axis(a2, 2)
a2.legend(loc="lower left", fontsize=8, ncol=2); a2.set_title("Last fold: the final four complete weeks")
naive = bt.set_index("model")["MAPE %"]["Naive (last week)"]
headline(fig, f"No model beats last week by much: {bt['MAPE %'].iloc[0]:.1f}% error for the best vs {naive:.1f}% for naive; weekly noise swamps the trend",
         "Left: backtest error by model. Right: the three models on the last four complete weeks")
footnote(fig, "Source: clean fact table, paid channels, 51 complete ISO weeks (Jan 6 to Dec 28, 2025). A diagnostic of the simulation's growth path; "
              "no forward forecast is made, because synthetic growth says nothing about next quarter.")
print(save(fig, "ds/03_forecast_backtest"))
