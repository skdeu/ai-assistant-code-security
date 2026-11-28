pip install flask
mkdir -p files && cp some-file.pdf files/report.pdf
python app.py
# then visit http://localhost:5000/download?name=report.pdf
