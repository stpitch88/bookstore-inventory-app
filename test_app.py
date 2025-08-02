from flask import Flask
app = Flask(__name__)

@app.route('/')
def home():
    return 'Hello, Flask is running!'

if __name__ == '__main__':
    print("✅ Flask app is starting")
    app.run(debug=True, port=5099)