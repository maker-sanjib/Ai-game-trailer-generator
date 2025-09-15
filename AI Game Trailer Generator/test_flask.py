from flask import Flask

app = Flask(__name__)

@app.route('/')
def hello():
    return "Flask is working!"

if __name__ == '__main__':
    print("Test server starting on http://localhost:5000")
    app.run(debug=True, host='localhost', port=5000)