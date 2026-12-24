# Optional local crop classifier

The Crop Recommendation Agent can use a locally trained scikit-learn classifier when `CROP_MODEL_PATH` points to a trusted model artifact. When it is not configured, the service uses its server-side Gemini recommendation path; if neither is configured it reports setup instructions instead of returning invented crop results.

## Train from reviewed local data

Create a CSV with at least 20 agronomist-reviewed examples and these columns:

```csv
soil_ph,temperature_c,humidity_percent,rainfall_mm,soil_type,season,crop
```

Only use validated examples that are appropriate for the target region and season. The training code intentionally does not bundle generated or unverified crop labels. Train with:

```powershell
py -m pip install -r backend\requirements.txt
py models\train_crop_model.py path\to\reviewed_crop_data.csv
```

Set this in `.env` to enable that model:

```dotenv
CROP_MODEL_PATH=models/crop_recommender.joblib
```

The model returns its highest-ranked crop classes, not calibrated confidence scores. Its ranking reflects its training data, which may not represent a farmer's field. Validate results with local extension services. Only load model files you trust: joblib/pickle artifacts can execute code when loaded.
