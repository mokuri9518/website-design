from flask import Flask, render_template

app = Flask(__name__)



@app.route('/')
def home():
    title ='Homework Assignment'
    description = "this is a homework assignment"
    leading = 'What to do'
    items =['using flask to do personal website','add some styles with CSS']
    return render_template('assignment.html', title=title, description=description, leading=leading, items=items,jump='/more')

@app.route('/more')
def more():
    title ='More Information'
    description = "Here is more information about the homework assignment"
    leading = 'this page still empty'
    items =['1','2','3']
    return render_template('assignment.html', title=title, description=description, leading=leading, items=items,jump='./')

app.run(debug=True)