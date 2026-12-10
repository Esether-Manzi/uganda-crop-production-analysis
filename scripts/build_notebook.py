"""Builds notebooks/uganda_crop_production.ipynb from the cells below.

Edit the cells here (or edit the notebook directly in Jupyter), then run:
    python scripts/build_notebook.py
    jupyter nbconvert --to notebook --execute --inplace notebooks/uganda_crop_production.ipynb
"""
from pathlib import Path
import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell

cells = [
md("""# What does Uganda grow, and how is it growing?

**An analysis of FAOSTAT crop data, 1990 to 2023**

Kobumanzi Esether · [GitHub](https://github.com/Esether-Manzi) · [Portfolio](https://kobumanzi.github.io)

Agriculture employs most Ugandans, and my final-year project ([CropAI](https://github.com/Esether-Manzi/crop_recommendation_system)) helps farmers choose crops for their soil. This notebook steps back to the national picture and answers five questions:

1. Which crops does Uganda produce most, and which take up the most land?
2. Can the trends in the data be trusted?
3. Which crops have grown and which have declined?
4. Did growth come from farming more land or from higher yields?
5. How do Uganda's yields compare with its neighbours'?

**Data:** FAO, FAOSTAT *Crops and livestock products* (CC BY 4.0), 20 crops in 8 East and Central African countries. `scripts/prepare_data.py` downloads and tidies it."""),

code("""import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from pathlib import Path

FIG = Path('../figures'); FIG.mkdir(exist_ok=True)
BLUE, MIST, RED, INK = '#164863', '#9bbec8', '#b5543c', '#0f2a3b'
plt.rcParams.update({'figure.dpi': 110, 'savefig.dpi': 160, 'axes.spines.top': False,
                     'axes.spines.right': False, 'axes.titleweight': 'bold', 'axes.titlesize': 13,
                     'axes.titlelocation': 'left', 'font.size': 11, 'axes.edgecolor': '#8a9aa5'})

df = pd.read_csv('../data/east_africa_crops.csv')
df.head()"""),

md("### A first look at the data\nOne row per country, crop, measure and year. The `flag` column is FAOSTAT's own note on where each figure came from."),

code("""print(f"{len(df):,} rows | {df.country.nunique()} countries | {df.crop.nunique()} crops | {df.year.min()} to {df.year.max()}")
print(df.measure.value_counts().to_string())
flags = {'A': 'Official figure', 'E': 'Estimated', 'I': 'Imputed by FAO', 'X': 'From an external organisation', 'M': 'Missing'}
df['flag'].map(flags).value_counts()"""),

code("""ug = df[df.country == 'Uganda']
wide = lambda m: ug[ug.measure == m].pivot(index='year', columns='crop', values='value')
P, A, Y = wide('production_t'), wide('area_ha'), wide('yield_kg_ha')
P.loc[2019:2024, ['Maize', 'Plantains (matooke)', 'Cassava', 'Coffee', 'Beans']].round(0)"""),

md("""## 2. Can the trends be trusted? (checked first, because it changes everything after it)

Before comparing years, I checked two things: **how each figure was produced**, and **whether any year shows sudden jumps across many crops at once**. Real harvests vary crop by crop; when many crops jump in the same year, it usually means the way the data was collected changed."""),

code("""flag_mix = (ug[ug.measure == 'production_t'].query('year >= 2018')
            .assign(source=lambda d: d.flag.map(flags))
            .pivot_table(index='year', columns='source', values='value', aggfunc='count', fill_value=0))
flag_mix"""),

code("""jumps = (P.pct_change(fill_method=None).abs() > 0.35).sum(axis=1).loc[1995:2023]

fig, ax = plt.subplots(figsize=(10, 3.8))
colors = [BLUE if n >= 6 else MIST for n in jumps]
ax.bar(jumps.index, jumps.values, color=colors, width=0.75)
ax.set_title('2008 stands out: 9 of 20 crops changed by more than 35% in one year')
ax.set_ylabel('Crops with a >35% jump')
ax.annotate('2008: likely a change in how data\\nwas collected (agricultural census)', xy=(2008, jumps[2008]),
            xytext=(1996.5, 7.6), fontsize=10, color=INK, arrowprops=dict(arrowstyle='-', color=INK, lw=.8))
ax.annotate('2017 to 2020: a second cluster', xy=(2019, jumps[2019]), xytext=(2010.5, 6.6), fontsize=10,
            color=INK, arrowprops=dict(arrowstyle='-', color=INK, lw=.8))
ax.set_xlim(1994.3, 2023.7)
fig.tight_layout(); fig.savefig(FIG / '01_data_breaks.png'); plt.show()"""),

code("""crops = ['Maize', 'Cassava', 'Plantains (matooke)', 'Millet']
fig, axes = plt.subplots(1, 4, figsize=(12, 3.2), sharex=True)
for ax, c in zip(axes, crops):
    s = P[c].loc[1995:2023] / 1e6
    ax.plot(s.index, s.values, color=BLUE, lw=2)
    ax.axvline(2008, color=RED, lw=1, ls='--')
    ax.set_title(c, fontsize=11); ax.set_ylim(0, None)
axes[0].set_ylabel('Million tonnes')
fig.suptitle('The 2008 break, crop by crop (dashed line)', x=0.01, ha='left', fontweight='bold')
fig.tight_layout(); fig.savefig(FIG / '02_break_by_crop.png'); plt.show()"""),

md("""**What this means for the analysis**

- **2008 is a break, not a harvest.** Maize doubled and cassava, plantains and millet roughly halved in the same year. That lines up with Uganda's 2008/09 agricultural census, so figures before and after 2008 should not be compared directly. I compare **2009 to 2011 with 2021 to 2023** instead.
- **A second, smaller cluster of jumps in 2017 to 2020.** Plantains more than doubled between 2016 and 2020, so plantain growth in particular should be read with caution.
- **2024 is provisional.** Not one 2024 production figure is official: 9 of 20 are FAO estimates or imputations and 10 come from external organisations. I treat **2023** as the latest reliable year.
- I average three years at each end to smooth out good and bad seasons."""),

md("## 1. What does Uganda grow most?"),

code("""recent = pd.DataFrame({'production_t': P.loc[2021:2023].mean(), 'area_ha': A.loc[2021:2023].mean()})
recent['share_of_area'] = recent.area_ha / recent.area_ha.sum()
recent.sort_values('production_t', ascending=False).head(10).style.format(
    {'production_t': '{:,.0f}', 'area_ha': '{:,.0f}', 'share_of_area': '{:.0%}'})"""),

code("""top = recent.sort_values('production_t').tail(12)
fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharey=True)
axes[0].barh(top.index, top.production_t / 1e6, color=[BLUE if c in ('Plantains (matooke)', 'Maize') else MIST for c in top.index])
axes[0].set_title('Production, million tonnes');
axes[1].barh(top.index, top.share_of_area, color=[BLUE if c in ('Plantains (matooke)', 'Maize') else MIST for c in top.index])
axes[1].set_title('Share of harvested land'); axes[1].xaxis.set_major_formatter(mtick.PercentFormatter(1, decimals=0))
for ax, col, fmt in ((axes[0], top.production_t / 1e6, '{:.1f}'), (axes[1], top.share_of_area, '{:.0%}')):
    for y, v in enumerate(col): ax.text(v, y, ' ' + fmt.format(v), va='center', fontsize=10)
fig.suptitle('Matooke and maize lead in tonnes and in land (2021 to 2023 average)', x=0.01, ha='left', fontweight='bold')
fig.tight_layout(); fig.savefig(FIG / '03_what_uganda_grows.png'); plt.show()"""),

md("""- **Matooke (plantains)** is the largest crop by weight, about **11.3 million tonnes** a year, followed by **sugar cane (6.1 Mt)** and **maize (4.4 Mt)**.
- By land, **matooke (26%) and maize (21%)** together cover almost half of the area harvested for these 20 crops. Cassava and beans follow at about 10% each, and coffee at 9%.
- Weight flatters heavy, watery crops such as sugar cane and matooke. Coffee is small by weight (about 0.46 Mt) but is a major export earner, which tonnes alone do not show."""),

md("## 3. Which crops grew, and which declined?"),

code("""before, after = P.loc[2009:2011].mean(), P.loc[2021:2023].mean()
change = (after / before - 1).dropna().drop('Vanilla').sort_values()

fig, ax = plt.subplots(figsize=(10, 6))
ax.barh(change.index, change.values, color=[RED if v < 0 else BLUE for v in change])
ax.axvline(0, color=INK, lw=.8)
ax.xaxis.set_major_formatter(mtick.PercentFormatter(1, decimals=0))
for y, v in enumerate(change):
    ax.text(v, y, f' {v:+.0%} ' if v > 0 else f' {v:+.0%} ', va='center', ha='left' if v > 0 else 'right', fontsize=10)
ax.set_xlim(change.min() - 0.6, change.max() + 0.9)
ax.set_title('Cash crops and maize grew; traditional staples declined\\nChange in production, 2009 to 2011 average vs 2021 to 2023 average')
fig.tight_layout(); fig.savefig(FIG / '04_growth_since_2009.png'); plt.show()"""),

md("""- **Grew most:** soya beans (+487%, from a small base), cocoa (+171%), Irish potatoes (+156%), **coffee (+151%)**, tea (+114%), **maize (+81%)** and sugar cane (+78%).
- **Declined:** **millet (−59%)**, groundnuts (−32%), sweet potatoes (−30%), sorghum (−29%), cassava (−27%) and beans (−15%).
- Together this points to a shift away from traditional food staples such as millet, sorghum and sweet potatoes, towards maize and crops that are sold for cash. Matooke's +144% is mostly the 2017 to 2020 jump flagged above, so I would not rely on it."""),

md("## 4. More land, or better yields?\n\nProduction = area × yield. Comparing the change in each tells us *how* a crop grew."),

code("""main = ['Maize', 'Coffee', 'Sugar cane', 'Rice', 'Sunflower', 'Cocoa', 'Beans', 'Cassava', 'Sorghum', 'Millet']
area_x = A.loc[2021:2023, main].mean() / A.loc[2009:2011, main].mean()
yield_x = Y.loc[2021:2023, main].mean() / Y.loc[2009:2011, main].mean()
prod_x = P.loc[2021:2023, main].mean() / P.loc[2009:2011, main].mean()
drivers = pd.DataFrame({'production': prod_x - 1, 'area': area_x - 1, 'yield': yield_x - 1}).sort_values('production')
drivers.style.format('{:+.0%}')"""),

code("""fig, ax = plt.subplots(figsize=(10, 5.6))
yy = np.arange(len(drivers))
ax.barh(yy + 0.2, drivers['area'], height=0.38, color=MIST, label='Change in land harvested')
ax.barh(yy - 0.2, drivers['yield'], height=0.38, color=BLUE, label='Change in yield per hectare')
ax.set_yticks(yy, drivers.index); ax.axvline(0, color=INK, lw=.8)
ax.xaxis.set_major_formatter(mtick.PercentFormatter(1, decimals=0))
ax.legend(loc='lower right', frameon=False)
ax.set_title('Growth came from more land; yields mostly fell\\n2009 to 2011 average vs 2021 to 2023 average')
fig.tight_layout(); fig.savefig(FIG / '05_land_vs_yield.png'); plt.show()"""),

md("""- **Maize:** land harvested nearly **doubled (+98%)** while yield per hectare **fell 8%**. All of the extra maize came from planting more land.
- **Coffee** follows the same pattern: land +175%, yield −9%. **Rice** land grew 159% but yield fell 39%.
- Only **cocoa (+44%)** and **sunflower (+22%)** improved their yields.
- **Cassava and beans** were planted on more land (+99% and +52%) yet produced *less*, because recorded yields fell by 64% and 44%.

Uganda cannot keep expanding farmland forever, so **raising yields is the bigger opportunity**. That means better seed, matching crops to soil, and fertiliser and soil management, which is the problem my CropAI project works on."""),

md("## 5. How do Uganda's yields compare with its neighbours'?"),

code("""def yields(crop):
    return (df[(df.crop == crop) & (df.measure == 'yield_kg_ha') & df.year.between(2021, 2023)]
            .groupby('country').value.mean().sort_values())

fig, axes = plt.subplots(1, 3, figsize=(13, 4.2))
for ax, crop in zip(axes, ['Maize', 'Coffee', 'Cassava']):
    s = yields(crop) / 1000
    ax.barh(s.index, s.values, color=[BLUE if c == 'Uganda' else MIST for c in s.index])
    for y, v in enumerate(s): ax.text(v, y, f' {v:.1f}', va='center', fontsize=10)
    ax.set_title(f'{crop}, tonnes per hectare'); ax.set_xlim(0, s.max() * 1.18)
fig.suptitle("Uganda's maize yield is second in the region; its recorded cassava yield is the lowest (2021 to 2023)",
             x=0.01, ha='left', fontweight='bold')
fig.tight_layout(); fig.savefig(FIG / '06_regional_yields.png'); plt.show()"""),

md("""- **Maize:** at **2.2 t/ha**, Uganda is second of eight countries, behind only Ethiopia (3.4 t/ha). Ethiopia shows that yields more than 50% higher are possible in the region.
- **Coffee:** Uganda gets **0.56 t/ha**, in the middle of the group. Rwanda and Burundi get 0.9 to 1.0 t/ha.
- **Cassava:** Uganda's recorded **2.2 t/ha** is far below every neighbour (6 to 16 t/ha). A gap that large is more likely a data or measurement issue than real farming. I would check it against Uganda Bureau of Statistics (UBOS) survey data before drawing any conclusion from it."""),

md("""## Summary

| Question | Finding |
|---|---|
| What does Uganda grow most? | Matooke (11.3 Mt), sugar cane (6.1 Mt) and maize (4.4 Mt). Matooke and maize cover about half of the harvested land. |
| Can the trends be trusted? | Only within consistent periods. 2008 is a data break (9 of 20 crops jump at once), there is a second cluster of jumps in 2017 to 2020, and 2024 figures are provisional. |
| What grew and what declined? | Since 2009 to 2011, coffee +151%, maize +81% and sugar cane +78%; millet −59%, sorghum −29% and cassava −27%. |
| More land or better yields? | Mostly more land. Maize land +98% while maize yield fell 8%. Only cocoa and sunflower raised their yields. |
| Compared with neighbours? | Maize yield is second of eight (2.2 t/ha vs Ethiopia's 3.4). Recorded cassava yield is the lowest and needs checking. |

**Limitations:** FAOSTAT figures are compiled from national sources, and some are estimated or imputed. A national total hides regional differences, and these data cannot show *why* yields changed (weather, disease, prices). Next steps would be to compare with UBOS Annual Agricultural Survey data, and to add rainfall and price data.

**Skills used:** pandas (reshaping, pivot tables, rolling comparisons), data-quality checks (source flags, break detection), matplotlib visualisation, and writing up findings for a non-technical reader."""),
]

nb = nbf.v4.new_notebook(cells=cells, metadata={
    'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'},
    'language_info': {'name': 'python'}})
out = ROOT / 'notebooks' / 'uganda_crop_production.ipynb'
nbf.write(nb, out)
print('wrote', out.relative_to(ROOT))
