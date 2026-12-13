ScamKavach

Hinglish scam message detection using Machine Learning

Many scam SMS and WhatsApp messages in India are written in Hinglish (Hindi in English letters). ScamKavach checks such a message and tells you whether it looks like a scam, and why.

Features
Shows Scam (red) or Looks Safe (green), with a scam score
Identifies the scam type: KYC, UPI, lottery, job, bill or loan
Highlights suspicious words in the message
Gives a short safety tip
Works on phone and PC
How It Works
Example messages are read from data.csv.
TF-IDF converts the words into numbers.
Logistic Regression learns which words point to which type of message.
A new message gets a score and a result.
Tech Stack

Python, Flask, pandas, scikit-learn, HTML and CSS

Run Locally
bash
python -m pip install -r requirements.txt
python app.py

Then open http://127.0.0.1:5000

Project Files
File	Purpose
app.py	Model and web page
data.csv	Labelled sample messages
requirements.txt	Required libraries
Try These
Message	Expected result
Aapka bank KYC expire ho gaya hai, link par click karein	Scam (KYC)
UPI PIN daalein aur 2000 cashback paayein	Scam (UPI)
Bhai kal class kitne baje hai	Looks Safe
Accuracy and Limitations
About 78% accuracy for Scam vs Safe (5-fold cross-validation).
The dataset is small: 96 sample messages, written with AI help, not collected from real users.
It can be wrong, especially with words it has not seen. Always verify with your bank or the official source.
Future Work
Add more real messages, with personal details removed
Support Hindi (Devanagari) script
Check links inside messages
Author

[Shivam Kumar]
