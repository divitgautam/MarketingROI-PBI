# %% [markdown]
# # 03 · Forecast and backtest
# A rolling-origin backtest of simple models on the full months, then the winner's forecast with an 80% band taken from its own backtest errors.
# Expect the simplest model to win on short, noisy series; say so. TODO: if the report ships a forecast file, load it and assert it equals the notebook's numbers.
# %%
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from IPython.display import display
from _setup import *
from data_io import *
d = facts()
m = monthly(d)
y = m.values.astype(float)
H = 6                                              # forecast horizon, months
START = min(10, max(6, len(y) - H - 3))            # first training window length
print(len(y), "full months", m.index[0].strftime("%b %Y"), "to", m.index[-1].strftime("%b %Y"))
assert len(y) >= START + H + 1, "too few full months for a rolling-origin backtest"
MODELS = {
    "Naive (last full month)": lambda h, n: np.repeat(h[-1], n),
    "Mean of last 3 months": lambda h, n: np.repeat(h[-3:].mean(), n),
    "Mean of last 6 months": lambda h, n: np.repeat(h[-6:].mean(), n),
    "Mean of all months": lambda h, n: np.repeat(h.mean(), n),
    "Linear trend": lambda h, n: np.polyval(np.polyfit(np.arange(len(h)), h, 1), np.arange(len(h), len(h) + n)),
    "Seasonal naive (same month last year)": lambda h, n: h[len(h) - 12:len(h) - 12 + n] if len(h) >= 12 else np.repeat(np.nan, n),
}
def backtest(fn):
    e = []
    for i in range(START, len(y) - H + 1):
        e += list(np.abs(y[i:i + H] - fn(y[:i], H)) / y[i:i + H])
    return np.array(e)
bt = pd.DataFrame([(k, np.nanmean(backtest(f)) * 100) for k, f in MODELS.items()], columns=["model", "mape"]).dropna().sort_values("mape").reset_index(drop=True)
display(bt.round(2))
best = bt.model.iloc[0]
errs = backtest(MODELS[best]); errs = errs[~np.isnan(errs)]; q80 = np.quantile(errs, .8)
print("best", best, "| MAPE", round(bt.mape.iloc[0], 2), "| 80% band +/-", f"{q80:.1%}")
# %% [markdown]
# ## 1. Backtest: which simple model wins
# %%
unit, div = ("M", 1e6) if y.mean() >= 1e6 else ("K", 1e3) if y.mean() >= 1e3 else ("", 1)
tr, te = y[:-H], y[-H:]
pred = MODELS[best](tr, H)
mape_hold = np.mean(np.abs(te - pred) / te) * 100
fig, (a1, a2) = new_fig(h=4.8, ncols=2, gridspec_kw={"width_ratios": [1, 1.25]}, left=0.2)
bar_h(a1, [k.replace(" (same month last year)", "\n(same month last year)") for k in bt.model], bt.mape.values, fmt=lambda v: f"{v:.2f}%", highlight=[0])
a1.set_title(f"Backtest error (MAPE), rolling origin, {H}-month horizon")
idx = m.index
a2.plot(idx[:-H], tr / div, color=GREY, marker="o", ms=3.5, lw=1.5, label="training months")
a2.plot(idx[-H:], te / div, color=BRAND, marker="o", ms=4.5, lw=2, label="actual (held out)")
a2.plot(idx[-H:], pred / div, color=INK, lw=1.8, ls="--", label=f"{best.split(' (')[0].lower()}, MAPE {mape_hold:.2f}%")
a2.fill_between(idx[-H:], pred * (1 - q80) / div, pred * (1 + q80) / div, color=ACCENT, alpha=.45, lw=0, label=f"80% band (+/-{q80:.1%})")
a2.set_ylim(0, max(y.max(), (pred * (1 + q80)).max()) / div * 1.15); a2.set_ylabel(f"{cfg['value_label']}, {unit}".strip(", ")); clean_axes(a2); a2.legend(loc="lower left", ncol=2, fontsize=8)
a2.set_title("Hold-out: last six months"); month_axis(a2)
headline(fig, f"'{best.split(' (')[0]}' wins the backtest at {bt.mape.iloc[0]:.2f}% error; TODO: say whether trend or seasonal models help",
         "Left: mean absolute percentage error of the candidate models. Right: the winner on the last six months")
footnote(fig, f"Source: clean fact table, {len(y)} full months. With so few points a seasonal pattern cannot be estimated. The band is the 80th percentile of the backtest error.")
print(save(fig, "ds/forecast_backtest"))
# %% [markdown]
# ## 2. Forecast with the 80% band
# %%
fut_idx = pd.date_range(m.index[-1] + pd.offsets.MonthBegin(1), periods=12, freq="MS")
f = MODELS[best](y, 12)
if np.isnan(f).any():                              # seasonal naive cannot reach 12 months out
    f = MODELS["Naive (last full month)"](y, 12)
fig, ax = new_fig(h=4.8)
ax.plot(m.index, y / div, color=BRAND, marker="o", ms=4, lw=2, label="actual (full months)")
ax.plot(fut_idx, f / div, color=INK, ls="--", lw=1.8, label=f"forecast: {f[0] / div:,.2f}{unit} a month")
ax.fill_between(fut_idx, f * (1 - q80) / div, f * (1 + q80) / div, color=ACCENT, alpha=.5, lw=0, label=f"80% band (+/-{q80:.0%})")
ax.set_ylim(0, max(y.max(), (f * (1 + q80)).max()) / div * 1.15); ax.set_ylabel(f"{cfg['value_label']}, {unit}".strip(", ")); clean_axes(ax); ax.legend(loc="lower left", ncol=3); month_axis(ax)
ltm = y[-12:].sum() if len(y) >= 12 else np.nan
headline(fig, f"Expect about {f[0] / div:,.2f}{unit} a month; TODO: compare the next 12 months with the last 12 ({f.sum() / ltm - 1:+.1%})",
         f"Monthly value: {len(y)} full months of actuals and a 12-month forecast")
footnote(fig, "Source: notebook backtest (the same method as the report's forecast). The band reflects month-to-month noise only; it is not a promise.")
print(save(fig, "ds/forecast_band"))
