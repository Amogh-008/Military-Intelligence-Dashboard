# Military Intelligence Dashboard

A Streamlit dashboard that analyzes the Global Terrorism Database (GTD),
detects threat patterns with machine learning, and visualizes results
through interactive maps, charts, predictions, and forecasts.

## 1. Get the dataset

1. Go to https://www.kaggle.com/datasets/START-UMD/gtd
2. Download the CSV (you'll need a free Kaggle account).
3. Rename it to `globalterrorism.csv` and place it inside the `data/` folder:

```
Military_Intelligence_Dashboard/data/globalterrorism.csv
```

## 2. Install dependencies

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 3. Train the attack prediction model

```bash
python train_attack_model.py
```

This creates:
- `models/attack_prediction_model.pkl`
- `models/feature_encoders.pkl`
- `models/target_encoder.pkl`

## 4. Run the app

```bash
streamlit run app.py
```

Streamlit automatically turns everything in `pages/` into sidebar navigation,
so you'll see: Home, Global Threat Map, Country Analysis, Attack Prediction,
Threat Level Prediction, Forecasting, AI Intelligence Report, Data Explorer,
and Settings.

## Notes

- The **Threat Level Prediction** model trains itself in-app (cached) since
  it's small and fast; the **Attack Prediction** model is trained once via
  `train_attack_model.py` because it's heavier.
- The **AI Intelligence Report** page works without any API key (template
  report). Optionally paste an Anthropic API key to get an LLM-written
  narrative version.
