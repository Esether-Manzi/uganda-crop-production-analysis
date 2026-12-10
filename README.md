# What does Uganda grow, and how is it growing?

A data analysis of Uganda's crop production from 1990 to 2023, using FAOSTAT data, Python and pandas. It also compares Uganda's yields with those of seven neighbouring countries.

**[Read the full notebook →](notebooks/uganda_crop_production.ipynb)**

## Key findings

**1. Matooke and maize dominate.** Over 2021 to 2023, matooke (plantains) averaged 11.3 million tonnes a year, sugar cane 6.1 Mt and maize 4.4 Mt. Matooke and maize together cover about half of the land harvested for the 20 crops studied.

![What Uganda grows](figures/03_what_uganda_grows.png)

**2. The data has breaks that change the story.** In 2008, 9 of 20 crops changed by more than 35% in a single year: maize doubled while cassava and millet halved. That is almost certainly a change in how the data was collected, so I only compare years after 2008. A second, smaller cluster of jumps appears in 2017 to 2020, and none of the 2024 figures are official yet.

![Data breaks](figures/01_data_breaks.png)

**3. Cash crops and maize grew; traditional staples declined.** From 2009–2011 to 2021–2023, coffee rose 151%, maize 81% and sugar cane 78%, while millet fell 59%, sorghum 29% and cassava 27%.

![Growth since 2009](figures/04_growth_since_2009.png)

**4. Growth came from more land, not better yields.** The land harvested for maize nearly doubled (+98%) while maize yield per hectare fell 8%. Coffee and rice follow the same pattern. Only cocoa and sunflower raised their yields.

![Land vs yield](figures/05_land_vs_yield.png)

**5. Regional comparison.** Uganda's maize yield (2.2 t/ha) is second of eight countries, behind Ethiopia (3.4 t/ha). Its recorded cassava yield (2.2 t/ha) is far below every neighbour (6 to 16 t/ha), which points to a measurement issue worth checking against Uganda Bureau of Statistics data.

![Regional yields](figures/06_regional_yields.png)

## Why it matters

Farmland cannot keep expanding, so raising yields is Uganda's bigger opportunity. That means better seed, matching crops to soil, and fertiliser and soil management. My final-year project, [CropAI](https://github.com/Esether-Manzi/crop_recommendation_system), works on that problem at the level of a single farm.

## Data

- **Source:** FAO. *FAOSTAT: Crops and livestock products* (bulk download for Africa, accessed December 2026). Licence: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **Scope:** 20 crops; production (tonnes), area harvested (ha) and yield (kg/ha); Uganda, Kenya, Tanzania, Rwanda, Burundi, Ethiopia, DR Congo and South Sudan; 1990 to 2024.
- **Data-quality flags** are kept for every value: official, estimated, imputed by FAO, or from an external organisation.
- `data/east_africa_crops.csv` is the tidy dataset the notebook uses (12,860 rows).

## Run it yourself

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/prepare_data.py      # downloads FAOSTAT data and rebuilds data/east_africa_crops.csv
jupyter notebook notebooks/uganda_crop_production.ipynb
```

## Project structure

```
data/east_africa_crops.csv        tidy dataset used by the notebook
notebooks/uganda_crop_production.ipynb   the analysis, with outputs
figures/                          charts exported by the notebook
scripts/prepare_data.py           downloads and tidies the FAOSTAT data
scripts/build_notebook.py         generates the notebook's cells
```

## Skills shown

pandas (reshaping, pivot tables, period comparisons) · data-quality checks (source flags, detecting breaks in a series) · matplotlib · explaining findings to a non-technical reader

## Limitations

FAOSTAT figures come from national sources and some are estimated or imputed. National totals hide regional differences, and these data cannot explain *why* yields changed (weather, disease, prices). Next steps: compare with UBOS Annual Agricultural Survey data, and add rainfall and price data.

---

Kobumanzi Esether · [Portfolio](https://kobumanzi.github.io) · [GitHub](https://github.com/Esether-Manzi)
