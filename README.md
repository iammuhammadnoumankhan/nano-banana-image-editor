# 🍌 Google Nano Banana Image Editor API

Advanced FastAPI wrapper for Google Gemini 2.5 Flash Image editing.

This project provides a powerful API for advanced image editing and generation using Google's Gemini 2.5 Flash model. It's built with FastAPI and offers a range of features from basic image generation to complex multi-image blending and style transfer.

![image](imgs/img1.png)

## Features

- **Image Generation**: Create new images from text prompts.
- **Image Editing**: Edit existing images based on text instructions.
- **Multi-Image Blending**: Blend multiple images together with a descriptive prompt.
- **Batch Processing**: Apply the same edit to a batch of images.
- **Image Comparison**: Compare two images to identify differences.
- **Style Transfer**: Transfer the style of one image to another.
- **Character Consistency**: Maintain character identity during edits.

## Getting Started

### Prerequisites

- Python 3.9+
- An environment with the required Python packages installed.
- A Google API key with access to the Gemini API.

### Installation

1.  **Clone the repository:**

    ```bash
    git clone https://github.com/your-username/nano-banana-image-editor.git
    cd nano-banana-image-editor
    ```

2.  **Create a virtual environment and activate it:**

    ```bash
    python -m venv venv
    source venv/bin/activate
    ```

3.  **Install the dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

4.  **Set up your environment variables:**

    Create a `.env` file in the root of the project and add your Google API key:

    ```
    GOOGLE_API_KEY="your_google_api_key"
    ```

### Running the Application

To start the FastAPI server, run the following command:

```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at `http://localhost:8000`.

### Docker
- **Build**
```bash
docker build -t nano-banana .
```
- **Run**
```bash
docker run -p 8000:8000 nano-banana
```
Or you can pull and run image from my dockerhub
- **PULL MY IMAGE**
```bash
docker pull imnoumankhan/nano-banana-image-editor:0.0.1
```
- **RUN IMAGE**
```bash
docker run -p 8000:8000 imnoumankhan/nano-banana-image-editor:0.0.1
```

## API Endpoints

The API provides the following endpoints:

- `POST /generate`: Generate new images from a text prompt.
- `POST /edit`: Edit an uploaded image with a prompt.
- `POST /blend`: Blend a base image with reference images.
- `POST /batch-edit`: Apply the same edit to multiple images.
- `POST /compare`: Compare two images.
- `POST /style-transfer`: Apply style from one image to another.
- `GET /download/{filename}`: Download a generated image.
- `GET /list-outputs`: List all generated outputs.
- `GET /`: Serves the frontend application.
- `GET /health`: Health check endpoint.

For more details on the request and response models, please refer to the FastAPI documentation at `http://localhost:8000/docs`.


- **`app.py`**: The main FastAPI application file.
- **`models.py`**: Pydantic models for request and response validation.
- **`services.py`**: Business logic for interacting with the Gemini API.
- **`frontend/`**: Contains the frontend application files.
- **`outputs/`**: Directory where generated images are saved.
- **`uploads/`**: Directory where uploaded images are temporarily stored.
- **`requirements.txt`**: A list of the Python dependencies.
- **`.env`**: Environment variable configuration.