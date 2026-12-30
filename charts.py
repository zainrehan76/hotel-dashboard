"""One function per chart. Each returns a Matplotlib figure."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

MAIN, ACCENT = "#1f6f78", "#e09f3e"
PALETTE = [MAIN, ACCENT, "#9e2a2b", "#5b8e7d", "#335c67", "#c9ada7", "#8d99ae"]
sns.set_theme(style="whitegrid", palette=PALETTE, font_scale=1.05)

def label(name):
    return name.replace("_", " ").title()

def _fig(title, x="", y=""):
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.set(title=title, xlabel=x, ylabel=y)
    return fig, ax

def _top(df, col, n=8):
    return df[df[col].isin(df[col].value_counts().head(n).index)]

def pie(df, col):
    s = df[col].value_counts()
    if len(s) > 6:
        s = s.head(5)
        s["Other"] = len(df) - s.sum()
    fig, ax = _fig(f"Share of records by {label(col)}")
    wedges, _, _ = ax.pie(s, autopct="%1.0f%%", colors=PALETTE, pctdistance=0.8)
    ax.legend(wedges, s.index, loc="center left", bbox_to_anchor=(1, 0.5))
    return fig

def histogram(df, col):
    fig, ax = _fig(f"Distribution of {label(col)}", label(col), "Records")
    data = df[df[col] <= df[col].quantile(0.99)]
    sns.histplot(data=data, x=col, bins=30, color=MAIN, ax=ax)
    return fig

def _monthly(df, date):
    return df.set_index(date).resample("MS")

def line(df, date, col):
    fig, ax = _fig(f"Monthly average {label(col)}", "Month", label(col))
    _monthly(df, date)[col].mean().plot(ax=ax, marker="o", color=MAIN)
    return fig

def area(df, date):
    total = _monthly(df, date).size().cumsum()
    fig, ax = _fig("Cumulative records over time", "Month", "Total records")
    ax.fill_between(total.index, total.values, color=MAIN, alpha=0.6)
    fig.autofmt_xdate()
    return fig

def bar(df, cat, num):
    s = df.groupby(cat)[num].mean().nlargest(10)
    fig, ax = _fig(f"Average {label(num)} by {label(cat)} (top 10)", f"Average {label(num)}", label(cat))
    sns.barplot(x=s.values, y=s.index, color=MAIN, ax=ax)
    return fig

def scatter(df, x, y, hue):
    data = _top(df, hue, 5)
    data = data.sample(min(len(data), 3000), random_state=1)
    fig, ax = _fig(f"{label(y)} vs {label(x)} (sample)", label(x), label(y))
    sns.scatterplot(data=data, x=x, y=y, hue=hue, alpha=0.5, s=18, ax=ax)
    return fig

def _dist(kind, df, cat, num, title):
    data = _top(df, cat, 6)
    data = data[data[num] <= data[num].quantile(0.99)]
    fig, ax = _fig(f"{title} of {label(num)} by {label(cat)}", label(cat), label(num))
    kind(data=data, x=cat, y=num, color=MAIN, ax=ax)
    ax.tick_params(axis="x", rotation=30)
    return fig

def box(df, cat, num):
    return _dist(sns.boxplot, df, cat, num, "Spread")

def violin(df, cat, num):
    return _dist(sns.violinplot, df, cat, num, "Density")

def heatmap(df, cols):
    corr = df[cols].corr()
    fig, ax = plt.subplots(figsize=(11, 7))
    sns.heatmap(corr, cmap="BrBG", center=0, annot=len(cols) <= 14, fmt=".2f", ax=ax)
    ax.set(title="Correlation between numerical features", xlabel="Feature", ylabel="Feature")
    return fig

def count(df, col):
    order = df[col].value_counts().head(10).index
    fig, ax = _fig(f"Count of records by {label(col)}", "Records", label(col))
    sns.countplot(data=df, y=col, order=order, color=ACCENT, ax=ax)
    return fig
