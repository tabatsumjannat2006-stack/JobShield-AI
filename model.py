"""Train a text classifier and separately detect explainable warning signals."""
import csv
import re
from pathlib import Path
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

DATA = Path(__file__).parent / "data" / "job_postings.csv"
WARNINGS = [
    ("Upfront payment", r"\b(?:registration|processing|onboarding|training|placement|verification|joining|release|recruitment) (?:fee|charges?|payment)\b|\b(?:security deposit|advance payment|refundable deposit|transfer money|pay before joining|pay an? advance)\b",
     "Do not pay to secure a job; independently verify any requested charges."),
    ("Sensitive financial information", r"\b(?:otp|bank pin|bank password|bank login credentials|account password|credit card details)\b",
     "Never share passwords, PINs or one-time codes with a recruiter."),
    ("Guaranteed selection or earnings", r"\b(?:guaranteed (?:job|placement|salary|employment|earnings|payout)|no interview(?: required)?|without (?:an? )?interview|instant selection|selected instantly)\b",
     "Confirm compensation, duties and the actual selection process."),
    ("Urgency or pressure", r"\b(?:today only|offer expires|pay immediately|transfer money now|limited slots|reserve your (?:seat|job)|urgent hiring)\b",
     "Take time to verify the employer before acting."),
    ("Task wallet or compulsory purchase", r"\b(?:recharge your (?:account|wallet)|task wallet|starter kit|mandatory equipment kit|deposit funds|premium membership)\b",
     "Be cautious of earning schemes requiring purchases or deposits."),
    ("Personal payment or hidden identity", r"\b(?:personal (?:upi|account|number)|company identity confidential|no company website|employer details are unavailable|employer information will be revealed)\b",
     "Use independent official company contact details to check the offer.")
]

def train_model(path=DATA):
    with Path(path).open(encoding="utf-8", newline="") as f:
        rows=list(csv.DictReader(f))
    train=[r for r in rows if r["split"]=="train"]
    test=[r for r in rows if r["split"]=="test"]
    model=Pipeline([
        ("tfidf",TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True)),
        ("classifier",LogisticRegression(max_iter=1000,C=4,random_state=42))
    ])
    model.fit([r["description"] for r in train],[int(r["label"]) for r in train])
    actual=[int(r["label"]) for r in test]
    predicted=model.predict([r["description"] for r in test])
    tn,fp,fn,tp=confusion_matrix(actual,predicted,labels=[0,1]).ravel()
    metrics={"train":len(train),"test":len(test),"total":len(rows),
             "accuracy":float(accuracy_score(actual,predicted)),
             "precision":float(precision_score(actual,predicted,zero_division=0)),
             "recall":float(recall_score(actual,predicted,zero_division=0)),
             "f1":float(f1_score(actual,predicted,zero_division=0)),
             "confusion":{"tn":int(tn),"fp":int(fp),"fn":int(fn),"tp":int(tp)}}
    return model,metrics

def analyze(model,text):
    if not isinstance(text,str) or not 30<=len(text.strip())<=12000:
        raise ValueError("Enter a job description of 30–12,000 characters.")
    text=text.strip()
    normalized = re.sub(r"\s+"," ",text.lower())
    score=round(float(model.predict_proba([text])[0][1])*100,1)
    warnings=[]
    for name,pattern,advice in WARNINGS:
        matches=list(dict.fromkeys(re.findall(pattern,normalized,flags=re.I)))
        if matches: warnings.append({"category":name,"matches":matches,"advice":advice})
    # Model score is a class probability on fictional training data, not a verified fraud probability.
    level="High caution" if score>=65 or len(warnings)>=2 else "Review carefully" if score>=45 or warnings else "Fewer detected signals"
    return {"classification":"Suspicious pattern" if score>=50 else "Lower-risk pattern",
            "model_score":score,"risk_level":level,"warnings":warnings,
            "word_count":len(text.split()),
            "disclaimer":"Educational estimate from a small synthetic dataset. A low score does not verify a job; a high score is not proof of fraud."}

if __name__=="__main__":
    import json
    _,metrics=train_model()
    print(json.dumps(metrics,indent=2))
