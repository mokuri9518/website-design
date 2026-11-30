from flask import Flask, render_template

app = Flask(__name__)

@app.route('/')
def home():
    title = "Welcome to My Flask App"
    description = "This is a simple Flask application."
    items =['python','flask','HTML','CSS']
    return render_template('index.html', title=title, description=description, items=items)

app.run(debug=True)