# SHARP-M Research Intelligence Dashboard

**Self-Healing and Adaptive Research for Planetary Materials**

An early-stage, literature-based research dashboard for exploring intrinsically self-healing conductive polymer nanocomposites and evidence relevant to extreme planetary environments.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Data

The starter app loads `data/SHARP_M_Verified_Literature_Dataset.csv` by default. You can also upload an updated CSV through the sidebar.

## Scientific limitations

- The included dataset is preliminary and requires full-text verification.
- Missing values are not estimated or treated as zero.
- Mechanical and electrical recovery are kept separate.
- The app describes evidence in the current database; it does not predict Mars compatibility.
- Missing fields in this dataset do not prove that a topic is absent from all published literature.

## Project status

Early-stage research and software prototype. No material prototype or Mars-environment validation is claimed.
