from flask import Flask, request, jsonify, render_template
from PIL import Image
import os
import pyjokes  # Importing PyJokes

app = Flask(__name__)

# Ensure a directory exists to save converted images
UPLOAD_FOLDER = 'static/converted_images'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Supported output types for image conversion
SUPPORTED_OUTPUT_TYPES = ["png", "jpg", "bmp"]

# Supported languages for jokes (custom keys mapped to PyJokes language codes)
SUPPORTED_LANGUAGES = {
    "Eng": "en",
    "Ger": "de",
    "Span": "es",
    "Ital": "it",
    "Frn": "fr"
}

# Index route with usage instructions
@app.route('/')
def index():
    instructions = """
    Welcome to the Flask App! 🎉

    Available Routes:
    1. **Convert an Image**:
        - Route: /convert
        - Method: POST
        - Parameters:
            - `image`: Upload an image file.
            - `output_type`: Specify the output format (e.g., png, jpg, bmp).
        - Result: Returns the converted image.

    2. **Get a Joke**:
        - Route: /joke
        - Method: GET
        - Parameters:
            - `language`: Provide the language code for the joke (e.g., Eng, Ger, Span, Ital, Frn).
        - Result: Returns a joke in the requested language.

    Supported Output Types: png, jpg, bmp
    Supported Joke Languages: English (Eng), German (Ger), Spanish (Span), Italian (Ital), French (Frn)
    """
    return render_template(
        'index.html', 
        instructions=instructions, 
        output_types=SUPPORTED_OUTPUT_TYPES, 
        joke_languages=SUPPORTED_LANGUAGES
    )

# Route for image conversion
@app.route('/convert', methods=['POST'])
def convert():
    if 'image' not in request.files or 'output_type' not in request.form:
        return jsonify(error="Missing 'image' or 'output_type' parameter."), 400

    image_file = request.files['image']
    output_type = request.form['output_type'].lower()

    if output_type not in SUPPORTED_OUTPUT_TYPES:
        return jsonify(error=f"Unsupported output type. Choose from {', '.join(SUPPORTED_OUTPUT_TYPES)}."), 400

    try:
        img = Image.open(image_file)
        # Convert image mode if required (e.g., for JPG format)
        if output_type == "jpg" and img.mode in ["RGBA", "LA"]:
            img = img.convert("RGB")

        # Save converted image
        output_filename = f"converted_image.{output_type}"
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
        img.save(output_path, output_type.upper())

        return jsonify(
            message="Image converted successfully!",
            download_url=f"/static/converted_images/{output_filename}"
        )
    except Exception as e:
        return jsonify(error=f"Error processing image: {str(e)}"), 500

# Route for jokes
@app.route('/joke', methods=['GET'])
def joke():
    language_key = request.args.get('language', 'Eng')  # Default to 'Eng'
    
    # Check if the provided language key is valid
    if language_key not in SUPPORTED_LANGUAGES:
        return jsonify(
            error=f"Unsupported language. Choose from {', '.join(SUPPORTED_LANGUAGES.keys())}."
        ), 400

    # Map the custom key to PyJokes language code
    pyjokes_language = SUPPORTED_LANGUAGES[language_key]

    try:
        joke_text = pyjokes.get_joke(language=pyjokes_language)
        return jsonify(
            language=language_key,
            joke=joke_text
        )
    except Exception as e:
        return jsonify(error=f"Error fetching joke: {str(e)}"), 500

# Run the app
if __name__ == '__main__':
    app.run(debug=True)
