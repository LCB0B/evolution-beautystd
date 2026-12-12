# Cultural evolution of beauty standards

[![PNAS](https://img.shields.io/badge/PNAS-10.1073%2Fpnas.2602380123-1a78c2)](https://www.pnas.org/doi/10.1073/pnas.2602380123)
[![arXiv](https://img.shields.io/badge/arXiv-2512.08861-B31B1B.svg)](https://arxiv.org/abs/2512.08861)
[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.11990046-blue)](https://zenodo.org/records/17638160)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Data and code to reproduce the figures of

> Louis Boucherie, Sagar Kumar, Katharina Ledebur, August Lohse and Karolina Śliwa.
> **Cultural evolution of beauty standards.**
> *Proceedings of the National Academy of Sciences* 123 (21), e2602380123 (2026).
> [doi:10.1073/pnas.2602380123](https://doi.org/10.1073/pnas.2602380123)

## Citation

```bibtex
@article{boucherie2026cultural,
  title   = {Cultural evolution of beauty standards},
  author  = {Boucherie, Louis and Kumar, Sagar and Ledebur, Katharina and Lohse, August and {\'S}liwa, Karolina},
  journal = {Proceedings of the National Academy of Sciences},
  volume  = {123},
  number  = {21},
  pages   = {e2602380123},
  year    = {2026},
  doi     = {10.1073/pnas.2602380123}
}
```

## Repository

```
evolution-beautystd/
├── data/             plot-ready CSV / JSON inputs
├── scripts/          one Python script per figure
├── figures/          figure outputs (PDF; the scripts also write PNG)
└── requirements.txt  Python dependencies
```

The repository is self-contained: each script in `scripts/` reads from `data/`
and writes to `figures/`.

```bash
pip install -r requirements.txt
cd scripts
python <script_name>.py
```

`utils.py` holds the shared plot style and is not run on its own.

## Runway-show network

On top of the figure data, we share the network of runway shows itself. It comes in
two files that go together.

### Who walked for whom

`data/network_shows_edges.csv` has one row each time a model walked for a brand in a
given year. A model who did the Prada show in 2015 and again in 2016 has two rows.
If she walked for Prada twice in 2015, that is still one row.

| Column | What it is |
|---|---|
| `model_id` | Identifier of the model, for example `model_00042` |
| `brand` | Name of the brand or designer |
| `year` | Year the show took place |

The file has 395,355 rows, for 18,330 models and 5,976 brands, from 1978 to 2026.
Half of the models have six appearances or fewer, and the busiest one has 773.

We collected the shows from two online fashion databases and merged the two lists.
The same model or brand is often spelled differently in the two (A.P.C. and APC,
Hyun Joo Hwang and Hyunjoo Hwang), so we matched them by name and by the shows they
have in common. Spring/summer collections are shown in the autumn of
the year before; `year` is always the year of the show, not of the season.

### What we know about each model

`data/network_shows_model_attributes.csv` has one row for each of the 18,330 models
of the network, and no one else. The names are removed. `model_id` is the same as in
the edges file, so the two files can be joined on it. The number itself means nothing,
and these IDs are not the ones used in the other files of this repository.

A cell is left empty when we do not have the information. The last column of the table
says how many models have a value.

| Column | What it is | Models with a value |
|---|---|---:|
| `model_id` | Identifier of the model | 18,330 |
| `gender` | `female`, `male` or `non-binary` | 17,491 (95%) |
| `ethnicity` | `White`, `Black`, `Asian`, `Hispanic/Latino`, `South Asian`, `Middle Eastern`, `Indigenous / Native American` or `Pacific Islander` | 10,558 (58%) |
| `height_cm` | Height in centimetres | 8,869 (48%) |
| `bust_cm` | Bust in centimetres (chest for men) | 8,865 (48%) |
| `waist_cm` | Waist in centimetres | 8,864 (48%) |
| `hips_cm` | Hips in centimetres | 8,864 (48%) |
| `dress_us` | US dress size, either one size or a range such as `2-4` (suit size for men) | 8,849 (48%) |
| `dress_eu` | EU dress size, same format | 8,848 (48%) |
| `shoe_us` | US shoe size | 8,712 (48%) |
| `shoe_eu` | EU shoe size | 8,713 (48%) |
| `shoe_uk` | UK shoe size | 8,440 (46%) |
| `whr` | Waist-to-hip ratio, waist divided by hips | 8,863 (48%) |
| `whtr` | Waist-to-height ratio, waist divided by height | 8,863 (48%) |
| `rfm` | Relative fat mass: 64 − 20 × height / waist, plus 12 for women | 8,679 (47%) |
| `quality_score` | How much we trust the measurements: 0, 1 or 2 (see below) | 8,870 (48%) |

Gender and ethnicity are the categories under which the model is listed in the
database. There are 10,352 women, 7,001 men and 138 non-binary models. When a model
has no listed gender we use the one we inferred for the paper from the first name and
the profile picture. Ethnicity is a single label per model, even though some models are
listed under more than one; the largest groups are White (6,573), Black (1,787),
Asian (1,094) and Hispanic/Latino (589).

The measurements are the ones agencies report on the model's public profile. Only one
of the two databases gives measurements, so only the models who have a profile there
have them, which is about half of the network: 8,863 models have height, bust, waist
and hips. Coverage is much better for
women (7,391 of 10,352) than for men (1,288 of 7,001). Because the models with
measurements are also the ones who work the most, they account for 80% of the rows of
the edges file.

`quality_score` comes from our cleaning of the measurements. A score of 0 means we
found nothing wrong, 1 means we corrected an obvious mistake, and 2 means something
looks off, for example a value that is far from the others, and we could not fix it.
In the paper we keep only the models with a score of 0. There are 7,570 of them here.

`rfm` needs to know whether the model is a woman or a man, so it is empty for
non-binary models and when the gender is missing.

To get started:

```python
import pandas as pd

edges = pd.read_csv("data/network_shows_edges.csv")
models = pd.read_csv("data/network_shows_model_attributes.csv")

# number of runway appearances of each model, next to their attributes
appearances = edges.groupby("model_id").size().rename("appearances")
models = models.join(appearances, on="model_id")

# the models we use for anything involving body measurements
measured = models[models["quality_score"] == 0]
```

### Brand centrality

![Runway-show network](figures/network_shows_spring.png)

Brands ranked by eigenvector centrality in the model–brand network. Degree
centrality is the share of all models who walked for the brand.

| Rank | Brand | Models | Degree centrality | Eigenvector centrality |
|---:|---|---:|---:|---:|
| 1 | Dolce & Gabbana | 3,014 | 0.164 | 0.111 |
| 2 | Valentino | 2,199 | 0.120 | 0.098 |
| 3 | Chanel | 1,712 | 0.093 | 0.096 |
| 4 | Dior | 1,913 | 0.104 | 0.095 |
| 5 | Fendi | 1,723 | 0.094 | 0.090 |
| 6 | Kenzo | 1,670 | 0.091 | 0.088 |
| 7 | Louis Vuitton | 1,919 | 0.105 | 0.085 |
| 8 | Prada | 1,841 | 0.100 | 0.084 |
| 9 | Givenchy | 1,583 | 0.086 | 0.083 |
| 10 | Dries Van Noten | 1,616 | 0.088 | 0.081 |

All brands are in `figures/network_shows_brand_centrality.csv`; `scripts/network_shows.py`
rebuilds the figure and the table.

## Figures

| Script | Shows |
|---|---|
| `age_distribution.py` | Age distribution of records, overall and per event type |
| `age_evolution.py` | Mean age of records per event type, 2000–2024 |
| `body_tails.py` | Tail quantiles (P10–P99) of female body measurements, 2000–2024 |
| `career_evolution.py` | Records per year, by category and by gender |
| `choropleth_models.py` | Models and records by country of origin |
| `entropy_evolution.py` | Entropy of categorical and numerical attributes, female models |
| `event_study_panel.py` | Event study around the 2006 Milan charter and the 2017 Paris regulation |
| `forest_plot_outliers_trends.py` | Trends in IQR, skewness and kurtosis of body measurements |
| `forest_plot_std_trends.py` | Trends in the standard deviation of body measurements |
| `heterogeneous_policy.py` | Policy effects across hierarchy tiers and cities |
| `hierarchy_table.py` | Top-30 brands by network prestige (table) |
| `intersectionality_panel.py` | Race × plus-size analysis, 2010–2024 |
| `measurement_evolution_plots.py` | Mean and standard deviation of body measurements per event type (female and male) |
| `network_analysis_panel.py` | Brand–model network: embeddings, tiers and prestige |
| `network_shows.py` | Runway-show network and brand centralities |
| `outliers_comparison.py` | Shape of measurement distributions, models vs NHANES, with PCA (female and male) |
| `pca_temporal_plot.py` | Yearly trajectory of female body composition in PCA space |
| `quantile_policy_analysis.py` | RFM quantiles, Milan and Paris vs control |
| `rfm_by_age_group.py` | RFM of models vs NHANES women, by age group |
| `rfm_tiers_sensitivity.py` | Sensitivity of top/bottom-10 % RFM rates to the number of tiers |

## External data

- **NHANES** (US CDC), public-use data: `data/nhanes_female_17_40.csv`,
  `data/nhanes_rfm_{female,male}_filtered.csv`, `data/pca_nhanes_projection_{female,male}.csv`.
  <https://www.cdc.gov/nchs/nhanes/index.htm>
- **Natural Earth**, public domain: the country shapefile in `data/naturalearth_110m_countries/`.
  <https://www.naturalearthdata.com/>
