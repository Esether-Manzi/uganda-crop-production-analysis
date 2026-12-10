"""Download FAOSTAT crop data for Africa and keep the rows this analysis needs.

Source: FAO. FAOSTAT, Crops and livestock products (QCL), bulk download for Africa.
https://www.fao.org/faostat/en/#data/QCL  (licence: CC BY 4.0)

Run from the project root:
    python scripts/prepare_data.py
It writes data/east_africa_crops.csv in tidy (long) format: one row per
country, crop, measure and year, with FAOSTAT's data-quality flag.
"""
from pathlib import Path
import urllib.request
import zipfile

import pandas as pd

URL = "https://bulks-faostat.fao.org/production/Production_Crops_Livestock_E_Africa.zip"
ROOT = Path(__file__).resolve().parents[1]
RAW_ZIP = ROOT / "data" / "raw" / "Production_Crops_Livestock_E_Africa.zip"
OUT = ROOT / "data" / "east_africa_crops.csv"

COUNTRIES = {
    "Uganda": "Uganda",
    "Kenya": "Kenya",
    "United Republic of Tanzania": "Tanzania",
    "Rwanda": "Rwanda",
    "Burundi": "Burundi",
    "Ethiopia": "Ethiopia",
    "Democratic Republic of the Congo": "DR Congo",
    "South Sudan": "South Sudan",
}

CROPS = {
    "Plantains and cooking bananas": "Plantains (matooke)",
    "Maize (corn)": "Maize",
    "Cassava, fresh": "Cassava",
    "Sweet potatoes": "Sweet potatoes",
    "Beans, dry": "Beans",
    "Sorghum": "Sorghum",
    "Millet": "Millet",
    "Rice": "Rice",
    "Potatoes": "Irish potatoes",
    "Groundnuts, excluding shelled": "Groundnuts",
    "Soya beans": "Soya beans",
    "Sesame seed": "Sesame (simsim)",
    "Sunflower seed": "Sunflower",
    "Coffee, green": "Coffee",
    "Tea leaves": "Tea",
    "Cocoa beans": "Cocoa",
    "Sugar cane": "Sugar cane",
    "Unmanufactured tobacco": "Tobacco",
    "Seed cotton, unginned": "Cotton",
    "Vanilla, raw": "Vanilla",
}

MEASURES = {"Production": "production_t", "Area harvested": "area_ha", "Yield": "yield_kg_ha"}
FIRST_YEAR, LAST_YEAR = 1990, 2024


def download() -> None:
    if RAW_ZIP.exists():
        print(f"Using cached {RAW_ZIP.relative_to(ROOT)}")
        return
    RAW_ZIP.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading {URL} ...")
    urllib.request.urlretrieve(URL, RAW_ZIP)


def tidy() -> pd.DataFrame:
    with zipfile.ZipFile(RAW_ZIP) as z:
        name = next(n for n in z.namelist() if n.endswith("_E_Africa.csv"))
        with z.open(name) as f:
            wide = pd.read_csv(f, encoding="latin-1", low_memory=False)

    wide = wide[wide["Area"].isin(COUNTRIES) & wide["Item"].isin(CROPS) & wide["Element"].isin(MEASURES)]

    years = range(FIRST_YEAR, LAST_YEAR + 1)
    values = wide.melt(id_vars=["Area", "Item", "Element"], value_vars=[f"Y{y}" for y in years],
                       var_name="year", value_name="value")
    flags = wide.melt(id_vars=["Area", "Item", "Element"], value_vars=[f"Y{y}F" for y in years],
                      var_name="year", value_name="flag")
    values["year"] = values["year"].str[1:].astype(int)
    flags["year"] = flags["year"].str[1:-1].astype(int)

    df = values.merge(flags, on=["Area", "Item", "Element", "year"])
    df = df.dropna(subset=["value"])
    df = df.rename(columns={"Area": "country", "Item": "crop", "Element": "measure"})
    df["country"] = df["country"].map(COUNTRIES)
    df["crop"] = df["crop"].map(CROPS)
    df["measure"] = df["measure"].map(MEASURES)
    return df.sort_values(["country", "crop", "measure", "year"]).reset_index(drop=True)


if __name__ == "__main__":
    download()
    data = tidy()
    data.to_csv(OUT, index=False)
    print(f"Wrote {len(data):,} rows to {OUT.relative_to(ROOT)}")
