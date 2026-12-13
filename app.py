import re
from pathlib import Path

import pandas as pd
from flask import Flask, render_template_string, request
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

# 1. Load data
data = pd.read_csv(Path(__file__).parent / "data.csv")

# 2. Turn text into numbers (TF-IDF)
vectorizer = TfidfVectorizer(ngram_range=(1, 2))
X = vectorizer.fit_transform(data["message"])

# 3. Train the model (Logistic Regression)
model = LogisticRegression(alpha=0.1, max_iter=1000, class_weight="balanced")
model.fit(X, data["type"])

TIPS = {
    "kyc": "Banks do not ask for OTP or KYC through message links.",
    "upi": "You never need to enter your UPI PIN to receive money.",
    "lottery": "You cannot win a lottery you never entered.",
    "job": "A genuine employer does not ask you to pay for a job.",
    "bill": "Check the bill only on the official app or office.",
    "loan": "Never pay an advance fee for a loan or investment.",
}


def check(message):
    vec = vectorizer.transform([message])
    if vec.nnz == 0:
        return {"label": "Not sure", "color": "#4b5563", "score": None,
                "words": [], "tip": "These words are new to the model."}
    probs = dict(zip(model.classes_, model.predict_proba(vec)[0]))
    scam = 1 - probs["safe"]
    if scam < 0.5:
        return {"label": "Looks Safe", "color": "#15803d", "score": round(scam * 100),
                "words": [], "tip": "Still, never share your OTP or PIN."}
    kind = max((k for k in probs if k != "safe"), key=probs.get)
    weights = model.coef_[list(model.classes_).index(kind)]
    names = vectorizer.get_feature_names_out()
    hits = sorted(((vec[0, i] * weights[i], names[i]) for i in vec.nonzero()[1]), reverse=True)
    return {"label": f"Scam ({kind.upper()})", "color": "#b91c1c", "score": round(scam * 100),
            "words": [w for s, w in hits[:5] if s > 0], "tip": TIPS[kind]}


PAGE = """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hinglish Scam Detector</title>
<style>
*{box-sizing:border-box}
body{margin:0;min-height:100vh;font-family:Inter,system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:#111827;line-height:1.55;
background:radial-gradient(circle at 15% 15%,#dbeafe 0,transparent 40%),radial-gradient(circle at 85% 75%,#e9d5ff 0,transparent 45%),#f8fafc;background-attachment:fixed}
header{text-align:center;padding:48px 16px 28px}
header h1{margin:0;font-size:clamp(24px,4vw,36px);font-weight:650;letter-spacing:-.02em}
header p{margin:8px 0 0;color:#6b7280;font-size:15px}
main{width:100%;max-width:560px;margin:0 auto;padding:0 16px;display:grid;gap:16px;align-items:start}
.box{min-width:0;margin:0;padding:24px;border-radius:20px;background:rgba(255,255,255,.55);border:1px solid rgba(255,255,255,.8);
backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px);box-shadow:0 10px 40px rgba(17,24,39,.07)}
label{display:block;margin-bottom:10px;font-size:14px;font-weight:600}
textarea{width:100%;font:inherit;font-size:16px;color:inherit;background:rgba(255,255,255,.6);border:1px solid rgba(17,24,39,.1);border-radius:12px;padding:14px;resize:vertical;outline:none}
textarea:focus{border-color:#111827}
button{font:inherit;cursor:pointer}
.main-btn{width:100%;margin-top:14px;padding:13px;border:0;border-radius:12px;background:#111827;color:#fff;font-weight:600}
.main-btn:hover{background:#374151}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px;align-items:center;font-size:13px;color:#6b7280}
.chip{border:1px solid rgba(17,24,39,.1);background:rgba(255,255,255,.5);border-radius:999px;padding:5px 13px;font-size:13px;color:#374151}
.verdict{margin:0;font-size:24px;font-weight:650}
.cap{display:block;font-size:12px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#6b7280;margin-bottom:6px}
.empty{margin:0;color:#6b7280;font-size:14px}
.score{margin:8px 0 0;font-size:14px;color:#6b7280}
.bar{height:6px;background:rgba(17,24,39,.08);border-radius:99px;overflow:hidden;margin:8px 0 18px}
.bar div{height:100%}
.msg{background:rgba(255,255,255,.6);border-radius:12px;padding:14px;overflow-wrap:anywhere;white-space:pre-wrap}
mark{background:none;color:inherit;font-weight:700;text-decoration:underline;text-underline-offset:3px}
.tip{margin:16px 0 0;font-size:14px;color:#4b5563}
footer{text-align:center;color:#6b7280;font-size:12px;padding:24px 16px}
@media (min-width:860px){
main{max-width:980px;grid-template-columns:1fr 1fr}
}
</style>
</head>
<body>
<header>
<h1>SCAM KAVACH</h1>
<p>Check suspicious SMS and WhatsApp messages using this Tool s</p>
</header>
<main class="{{ 'has-result' if r else '' }}">
<form method="post" class="box">
<label for="message">Paste your message</label>
<textarea id="message" name="message" rows="5" placeholder="Example: Aapka KYC expire ho gaya hai..." required>{{ message }}</textarea>
<button class="main-btn">Check Message</button>
<div class="chips">Try:
<button type="button" class="chip" data-t="Aapka bank KYC expire ho gaya hai, link par click karein">KYC</button>
<button type="button" class="chip" data-t="UPI PIN daalein aur 2000 cashback paayein">UPI</button>
<button type="button" class="chip" data-t="Bhai kal class kitne baje hai">Normal</button>
</div>
</form>
{% if r %}
<section class="box">
<span class="cap">Result</span>
<h2 class="verdict" style="color:{{ r.color }}">{{ r.label }}</h2>
{% if r.score is not none %}
<p class="score">Scam score: <b>{{ r.score }}%</b></p>
<div class="bar"><div style="width:{{ r.score }}%;background:{{ r.color }}"></div></div>
{% endif %}
<div class="msg">{% for text, hit in parts %}{% if hit %}<mark>{{ text }}</mark>{% else %}{{ text }}{% endif %}{% endfor %}</div>
<p class="tip">{{ r.tip }}</p>
</section>
{% else %}
<section class="box">
<span class="cap">Result</span>
<p class="empty">Paste a message and press Check Message. The result will appear here.</p>
</section>
{% endif %}
</main>
<footer>The result can be wrong, so verify with your official source.</footer>
<script>
document.querySelectorAll(".chip").forEach(b => b.onclick = () => {
  document.getElementById("message").value = b.dataset.t;
});
</script>
</body>
</html>
"""


def highlight(message, words):
    skip = {"aapka", "aapke", "ho", "hai", "par", "ke", "ki", "ka", "se", "me", "aur", "your", "the", "to", "is", "you"}
    bits = {part for w in words for part in w.split()} - skip
    return [(t, t.lower() in bits) for t in re.split(r"(\w+)", message)]


app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def home():
    message = request.form.get("message", "").strip()
    r = check(message) if message else None
    parts = highlight(message, r["words"]) if r else []
    return render_template_string(PAGE, message=message, r=r, parts=parts)


if __name__ == "__main__":
    app.run(debug=True)
