# Climate Refuge Early Warning System
Data pipeline stage. No model or frontend yet.

## Run
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    pytest
    # Windows PowerShell: $env:PYTHONPATH="src"    macOS/Linux: export PYTHONPATH=src
    python -m pipeline.ifi
    python -m pipeline.points india
    python -m pipeline.nasa_power india
    python -m pipeline.points asia
    python -m pipeline.nasa_power asia
    python -m pipeline.worldbank
    python -m pipeline.coverage

The climate download makes one request per sampling point and can take a long time. It is safe to rerun.

## Data folders
`raw` original files, `cache` API responses, `interim` sampling points, `processed` cleaned tables. None are committed.

## Known limitations
- IFI covers floods only, ends in 2023 and has very few displacement values. It cannot train a displacement model.
- A state-month without a record is not proof that no flood happened.
- Sampling points give an approximate regional average, not an exact area-weighted one.

## New GitHub repository
Create an empty repository on GitHub, then:

    git init
    git add .
    git commit -m "Set up data pipeline"
    git branch -M main
    git remote add origin <your-new-repo-url>
    git push -u origin main
