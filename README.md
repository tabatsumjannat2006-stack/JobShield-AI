# JobShield AI
## AI-Powered Fake Job Detection and Scam Analysis System

A beginner/intermediate academic machine learning prototype that analyzes a job posting, classifies its text pattern, highlights warning phrases and offers verification guidance.

## Run on Windows (recommended)
1. Download the project ZIP.
2. Open File Explorer with Windows + E. Find the ZIP, right-click it and choose Extract All.
3. Open the extracted JobShieldAI folder. Do not open the ZIP itself in VS Code.
4. Double-click start.cmd (Windows may display it as Start). Python 3.10+ must be installed.
5. First launch creates a local virtual environment and installs scikit-learn (internet is required for this installation).
6. Wait for the browser to open. Keep the command window open while using the dashboard.
7. Choose Suspicious example or Lower-risk example, or paste a job description and click Analyze posting.
8. Click Save report to export a text report. Press Ctrl+C in the command window to stop the server.

If the browser does not open, copy the local address printed in the command window. Do not open index.html by itself.

### Run manually in VS Code
File > Open Folder > select the extracted JobShieldAI folder. Open Terminal > New Terminal.

```powershell
python -m pip install -r requirements.txt
python app.py --open
```

If python is not recognized on Windows, try py instead. On macOS/Linux, use python3 if needed. The app starts at http://127.0.0.1:8000 (or a free port if occupied).

## Features
- Job description analysis using a trained Logistic Regression classifier.
- TF-IDF unigram and bigram feature extraction.
- Suspicious-pattern vs lower-risk-pattern classification.
- Model risk score and separately rule-based caution level.
- Highlighted warning phrases and categories with explanations.
- Sample examples, reset, report download and model performance display.
- Local processing; no account, API key, or database required.

## Dataset and methodology
The included CSV contains **76 fictional descriptions**, manually authored for this project. There are 60 training descriptions (30 per class) and 16 separately authored holdout descriptions (8 per class). Labels: 0 = lower-risk pattern, 1 = suspicious pattern. These are illustrative labels, not verified job fraud records.

1. Load description and label from the CSV.
2. Separate the explicit training and holdout sets.
3. Fit TF-IDF on training text only. It converts words and word pairs into weighted numeric features.
4. Train Logistic Regression on training features.
5. Evaluate the classifier on the separate holdout set, reporting accuracy, precision, recall and F1.
6. For a new posting, get the model score for the suspicious class using predict_proba.
7. Separately search for warning phrases using regular expressions.
8. Display both results and practical verification guidance.

Development-environment demonstration metrics: holdout accuracy 93.75% (15/16), precision 88.89%, recall 100%, F1 94.12%, with confusion matrix TN=7, FP=1, FN=0, TP=8. These tiny, synthetic holdout results do not establish real-world performance.

The ML score is not a calibrated probability of genuine fraud. The caution level is High caution if ML score is at least 65 or at least 2 warning categories match; Review carefully if score is at least 45 or any warning category matches; otherwise Fewer detected signals. This is an illustrative rule. A low score cannot establish legitimacy and a high score is not proof of fraud. Keywords can occur in legitimate descriptions; absence of keywords does not imply safety.

## Architecture
```
Job text input
      |
      v
Length validation
      |
      +-----------------------------+
      |                             |
      v                             v
TF-IDF transformation        Keyword matching
      |                             |
      v                             v
Logistic Regression           Warning categories
      |                             |
      +-------------+---------------+
                    v
           Score and caution level
                    |
                    v
        Dashboard and text report
```

## File structure
- app.py — Python local web backend, routes and startup
- model.py — classifier, evaluation and warning phrase logic
- data/job_postings.csv — fictional labeled data
- data/build_dataset.py — source for reproducible dataset creation
- static/index.html — dashboard structure
- static/style.css — responsive design
- static/app.js — user interaction, API call and report export
- start.cmd — Windows launcher
- requirements.txt — dependency list
- tests/test_model.py — model and API tests

## Development commands
```sh
python model.py
python -m unittest discover -s tests -v
python data/build_dataset.py
```

## Viva preparation
**What is NLP?** Natural Language Processing allows computers to process and analyze human language.

**What is TF-IDF?** Term Frequency–Inverse Document Frequency weights words according to their frequency in a document and their relative rarity across documents.

**Why Logistic Regression?** It is a simple, interpretable binary classification model suitable for sparse text features.

**Why separate training and test data?** Holdout examples provide an evaluation on descriptions that were not used to train the model.

**What is precision?** The fraction of postings classified as suspicious that have a suspicious label in the evaluation set.

**What is recall?** The fraction of labeled suspicious postings detected by the model.

**Is the dataset real?** No. It is explicitly fictional and intended to demonstrate the workflow.

**Is the keyword detector the ML model?** No. Regex matches warning phrases; Logistic Regression learns from labeled examples. The dashboard reports both.

**What is future scope?** Obtain ethically sourced, verified and representative job-posting data, validate with independent real-world examples, evaluate calibration and fairness, add multilingual analysis, and refine warning detection with expert review.

## Limitations and privacy
This is an educational prototype, not a fraud-verification service. Its small synthetic dataset cannot represent all legitimate or fraudulent job patterns. It primarily handles English. It does not check the actual employer, link, recruiter or company registration. All analysis stays on localhost; entered text is not stored. If used for real job decisions, independently verify the employer and opening.
