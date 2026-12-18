# Electricity Consumption and Temperature in Türkiye

AIEN4101 Introduction to Data Science · PGroup13 (Hude El-Hilali, Ahmet Serdar Sarı, Hande Nur Uygun)

Repository: https://github.com/Sserdarsar/AIEN4101-PGroup13

How much of Türkiye's hourly electricity consumption is explained by temperature, time of day, weekday and holidays?

## Structure

```
data/
  PGroup13_raw_data.xlsx       all raw tables in one workbook
  raw/
    epias/                     EPİAŞ real-time consumption, one JSON per month (unchanged API responses)
    epias_manual_export/       2024 export downloaded by hand from the website (test before the proposal)
    open_meteo/                Open-Meteo hourly weather, one JSON per province (unchanged)
    holidays/                  holidays package output + manual additions (idari izin days)
    epias_uecm/                EPİAŞ final settlement consumption (UEÇM) 2024, one JSON per month (unchanged)
    epias_realtime_consumption_2021_2025.csv      all months flattened, values unchanged
    open_meteo_hourly_8_provinces_2022_2025.csv   all provinces flattened, values unchanged
    collection_summary.json    row accounting and checks written by the collection notebook
    collection_check_rerun.json   checks repeated from the saved files, without downloads
  reference/
    province_population_2024.csv   TÜİK ADNKS 2024, used for the weights
    tuik_adnks_province_population.xlsx   TÜİK ADNKS province table 2007–2025, as downloaded
  processed/                   output of 03_preprocessing.ipynb
    hourly_clean_2022_2025.csv     clean hourly dataset, 35,064 rows (2022–2025), no missing values
    linear_design_2022_2025.csv    same rows, one-hot encoded for the linear model
    preprocessing_log.csv          every step: found, done, why, rows affected, notebook section
    before_after.csv               rows and missing values per column, raw vs. clean
    base_temperature_search.csv    MAE of the 36 degree-hour base pairs
    population_weights.csv, yearly_means.csv
    uecm_check_2024.csv            real-time vs. UEÇM, hour by hour
    analysis/                    output of 04_analysis.ipynb: result tables of RQ1–RQ4, experiment log,
                                 hourly 2025 predictions
notebooks/
  01_data_collection.ipynb
  01_data_collection_colab_run.ipynb   outputs of the collection run (10 Dec 2026, Colab)
  02_first_look.ipynb                  reproduces the tables and figure of the collection report
  03_preprocessing.ipynb               raw files -> clean hourly dataset + preprocessing log
  04_analysis.ipynb                    RQ1–RQ4; course methods vs. competition-style models; test year 2025
  05_visualization.ipynb               the 12 final figures, in report and slide size
reports/
  PGroup13_Proposal.pdf
  PGroup13_Data_Collection_Report.pdf
  PGroup13_Preprocessing_Log.pdf
  PGroup13_Analysis_Results.pdf        results of the analysis and learning milestone
  PGroup13_Final_Report.pdf            final report of the project
  PGroup13_Presentation.pdf            presentation slides (15 slides)
  figures/                             Figure 1 of the collection report; fig_rq*.png from 04_analysis
    final/                             final figures for the report (05_visualization)
    slides/                            the same figures in slide size
  source/                              text of the three documents and the scripts that build the PDFs
tests/
  mock_services.py                     fake EPİAŞ and Open-Meteo services for an offline test
tools/
  uecm_download_colab.ipynb            downloads UEÇM 2024 in Colab (used once, 15 Dec 2026)
```

Data collection deliverables (Milestone 2): see reports/PGroup13_Data_Collection_Report.pdf, Section 8.
Data preprocessing deliverables (Milestone 3): notebooks/03_preprocessing.ipynb, data/processed/, reports/PGroup13_Preprocessing_Log.pdf.
Analysis and learning deliverables (Milestone 4): notebooks/04_analysis.ipynb, data/processed/analysis/, reports/PGroup13_Analysis_Results.pdf.
Visualization deliverables (Milestone 5): notebooks/05_visualization.ipynb, reports/figures/final/ and slides/, reports/PGroup13_Final_Report.pdf, reports/PGroup13_Presentation.pdf.

## Run the collection

```bash
pip install -r requirements.txt
cp .env.example .env        # then write your EPİAŞ username (e-mail) and password into .env
jupyter notebook notebooks/01_data_collection.ipynb    # Run All
```

`.env` is listed in `.gitignore`: the password is never committed.
Downloads are resumable; files that already exist are skipped.

In Google Colab: put the folder in My Drive and add the secrets EPIAS_USERNAME and EPIAS_PASSWORD (key icon). The collection run of 10 Dec 2026 was made this way (notebooks/01_data_collection_colab_run.ipynb).

## Run the preprocessing

```bash
jupyter notebook notebooks/03_preprocessing.ipynb    # Run All, about 15 seconds
```

No login is needed: the 2024 UEÇM files for Step 3 are already in `data/raw/epias_uecm/` (downloaded with
`tools/uecm_download_colab.ipynb` and the EPİAŞ login in Colab secrets).

## Run the analysis and the figures

```bash
jupyter notebook notebooks/04_analysis.ipynb         # Run All, about 35 minutes on 2 CPU cores
jupyter notebook notebooks/05_visualization.ipynb    # Run All, under a minute (reads the results of 04)
```

All random steps use fixed seeds, so a new run gives the same numbers. In Colab, 04 installs LightGBM, XGBoost
and CatBoost itself. The PDFs are rebuilt with `python reports/source/build_analysis_report.py`,
`build_final_report.py` and `build_presentation.py` (needs `weasyprint` and `markdown`).

## Sources

* EPİAŞ Transparency Platform, real-time consumption (seffaflik.epias.com.tr). Reuse allowed with the source named.
* Open-Meteo Historical Weather API (open-meteo.com), CC BY 4.0.
* `holidays` Python package (Türkiye); religious holiday dates checked against Borsa İstanbul's official holiday list.
* TÜİK, Adrese Dayalı Nüfus Kayıt Sistemi (ADNKS), table Yıllara Göre İl Nüfusları (data.tuik.gov.tr).

Course project only. All data come from public sources and contain no personal data.
