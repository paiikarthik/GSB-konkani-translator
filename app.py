from flask import Flask, render_template, request, jsonify

# Create Flask application
app = Flask(__name__)


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Translation API
@app.route("/translate", methods=["POST"])
def translate():

    # Receive JSON data from JavaScript
    data = request.get_json()

    # Get data from JSON
    source_text = data.get("text")
    source_lang = data.get("source_lang")
    target_lang = data.get("target_lang")

    # Display received data in terminal
    print("Text:", source_text)
    print("From:", source_lang)
    print("To:", target_lang)

    # Temporary translation
    translated_text = "Translation Text"

    # Send translation back to JavaScript
    return jsonify({
        "translation": translated_text
    })


# Start Flask server
if __name__ == "__main__":
    app.run(debug=True)

