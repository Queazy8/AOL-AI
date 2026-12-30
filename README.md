# Crop Recommender

A Streamlit web app that suggests which crops suit a farm's soil and weather.
Built for the Artificial Intelligence AoL project (COMP6065001).

**Problem:** SDG 13 Climate Action, problem iv: unpredictable agricultural yields due to climate variability.
Planting a crop that doesn't suit local conditions is one cause of poor yields. The app compares a farm's
soil test results and weather with data on 22 crops and suggests the best matches.

## Files

| File | What it is |
|---|---|
| `train_model.ipynb` | Colab notebook that compares six algorithms, tests the chosen one and saves it |
| `app.py` | The Streamlit web app |
| `crop_info.py` | English name, Indonesian name and type of each crop |
| `requirements.txt` | Library versions for the app (the notebook installs the same scikit-learn version) |
| `crop_model.joblib`, `model_info.json` | The trained model and its details. The notebook makes them (step 1) |

## Step 1: Train the model in Google Colab

1. Open [colab.research.google.com](https://colab.research.google.com), click **File → Upload notebook** and choose `train_model.ipynb`.
2. Click **Runtime → Run all**. You don't need a GPU or a Kaggle account. It takes 1–2 minutes.
3. Your browser downloads `training_outputs.zip`. Unzip it.
4. Copy `crop_model.joblib` and `model_info.json` into this folder, next to `app.py`.
   Keep the four PNG charts for the report and slides.

If the dataset download fails, download `Crop_recommendation.csv` from the
[Kaggle page](https://www.kaggle.com/datasets/atharvaingle/crop-recommendation-dataset),
upload it in Colab's Files panel, and run all again.

## Step 2: Run the app on your computer (optional)

You need Python 3.12 or newer.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The app opens at http://localhost:8501.

## Step 3: Put the project on GitHub

Easiest way, without Git:

1. On [github.com](https://github.com), click **New repository**, name it (for example `crop-recommender`),
   choose **Public**, and click **Create repository**.
2. Click **uploading an existing file**, drag in `app.py`, `crop_info.py`, `requirements.txt`, `README.md`,
   `train_model.ipynb`, `crop_model.joblib` and `model_info.json`, then click **Commit changes**.

With Git:

```bash
git init
git add app.py crop_info.py requirements.txt README.md train_model.ipynb crop_model.joblib model_info.json .gitignore
git commit -m "Crop recommender app"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/crop-recommender.git
git push -u origin main
```

The model file is about 8 MB, well under GitHub's 100 MB limit, so you don't need Git LFS.

## Step 4: Deploy on Streamlit Community Cloud (free)

1. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
2. Click **Create app** and choose to deploy an app you already have on GitHub.
3. Fill in: repository `YOUR-USERNAME/crop-recommender`, branch `main`, main file path `app.py`.
4. Open **Advanced settings** and choose **Python 3.12** (the pinned libraries need 3.12 or newer).
5. Click **Deploy**. The first start takes a few minutes while it installs the libraries.

Free apps go to sleep when nobody has visited them for a while. Open the link a few minutes before you
present, and click the wake-up button if the app is asleep.

## User manual

1. Enter your soil test values: nitrogen (N), phosphorus (P), potassium (K) and soil pH.
2. Enter your local weather: average temperature (°C), humidity (%) and rainfall (mm).
3. Click **Recommend crops**.
4. Read the result:
   - **Best match** (green): the model is at least 60% sure. Below it you see the crop's Indonesian name,
     its type, and a table comparing your values with the crop's typical conditions.
   - **No clear match** (yellow): the model is less than 60% sure. Check your values. The conditions may
     not suit any of the 22 crops.
   - **Outside the range** (yellow): at least one value is outside what the model saw in training,
     so the result is less reliable.
   - **Top 3 suggestions**: the three most likely crops and how sure the model is about each.
5. For a demo, pick a crop under **Demo: fill in the typical conditions of a crop**, then click **Recommend crops**.

Hover over the **?** next to an input to see the range of values in the training data.

## How it works

- **Data:** the Kaggle Crop Recommendation Dataset: 2,200 rows (100 for each of 22 crops) with 7 inputs.
- **Choosing a model:** the notebook compares Logistic Regression, K-Nearest Neighbors, Support Vector Machine,
  Decision Tree, Random Forest and Gaussian Naive Bayes with 5-fold cross-validation. Random Forest and
  Gaussian Naive Bayes tie at about 99.5%. The notebook keeps Random Forest because its confidence values are
  meaningful: on random combinations of inputs it is usually under 60% sure, while Naive Bayes is 99%+ sure
  most of the time, which would make the app's "no clear match" warning useless.
- **Testing:** the chosen model is tested once on 440 rows it never saw during training. The notebook prints the
  accuracy, a per-crop report, a confusion matrix and which inputs matter most.

## Limitations

- The dataset was built from Indian rainfall, climate and fertilizer data, not Indonesian measurements, and
  some of its crops (such as chickpea, lentil and moth bean) are rarely grown in Indonesia.
- Users need soil test values for N, P, K and pH.
- The dataset is clean and balanced, so accuracy on real farm data would be lower than the test score.
- The app doesn't consider market prices, water access, pests or the farmer's experience.

## Credits

Dataset: [Crop Recommendation Dataset](https://www.kaggle.com/datasets/atharvaingle/crop-recommendation-dataset)
by Atharva Ingle on Kaggle.
