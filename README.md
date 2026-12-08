# Virginia & DC Flight Reliability Explorer

## Team members
Amare Price, Manas Patkar, Arghawan Nazari, Humza Ahmed, Kushmita Kaur

## Region
Virginia and Washington, DC (airports IAD, DCA, ORF and RIC), August 2025 to July 2026.

## Files
- `project.ipynb`: the analysis notebook, organized by the six phases
- `app.py`: the Streamlit app
- `requirements.txt`: Python packages used
- `data/flights_VirginiaDC.csv`: regional flight file, unchanged
- `data/carriers.csv`: airline code lookup
- `data/airports.csv`: airport lookup
- `data/flights_clean.csv`: cleaned file saved in Phase 3

## How to run the app
1. Install the packages: `pip install -r requirements.txt`
2. From this folder, run: `streamlit run app.py`
3. The app opens in your browser at http://localhost:8501
