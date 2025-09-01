import os
import time
from typing import List
from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import logging
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import os

from models import (
    ImageRequest, MultiImageRequest, BatchEditRequest, 
    CompareRequest, ImageResponse, EditType
)
from services import GeminiImageService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global service instance
image_service = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global image_service
    image_service = GeminiImageService()
    yield
    # Cleanup if needed

app = FastAPI(
    title="🍌 Google Nano Banana Image Editor API",
    description="Advanced FastAPI wrapper for Google Gemini 2.5 Flash Image editing",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/assets", StaticFiles(directory="frontend/assets"), name="assets")

# @app.get("/")
# async def root():
#     return {
#         "message": "🍌 Google Nano Banana Image Editor API",
#         "version": "1.0.0",
#         "features": [
#             "Image generation",
#             "Image editing",
#             "Multi-image blending",
#             "Batch processing",
#             "Image comparison",
#             "Style transfer",
#             "Character consistency"
#         ]
#     }

# Serve the main page
@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    with open("frontend/index.html", "r") as f:
        return HTMLResponse(content=f.read())

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "nano-banana-api"}

@app.post("/generate", response_model=ImageResponse)
async def generate_image(
    prompt: str = Form(...),
    count: int = Form(1),
):
    """Generate new images from text prompt"""
    try:
        start_time = time.time()
        output_paths = await image_service.generate_image(prompt, count)
        
        return ImageResponse(
            success=True,
            message=f"Generated {len(output_paths)} images",
            output_paths=output_paths,
            processing_time=time.time() - start_time
        )
    except Exception as e:
        logger.error(f"Generation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/edit", response_model=ImageResponse)
async def edit_image(
    image: UploadFile = File(...),
    prompt: str = Form(...),
    preserve_identity: bool = Form(True),
):
    """Edit uploaded image with prompt"""
    try:
        start_time = time.time()
        
        # Save uploaded file
        content = await image.read()
        filename = image.filename
        image_path = await image_service.save_upload_file(content, filename)
        
        # Edit image
        output_path = await image_service.edit_image(
            image_path, prompt, preserve_identity
        )
        
        return ImageResponse(
            success=True,
            message="Image edited successfully",
            output_paths=[output_path],
            processing_time=time.time() - start_time
        )
    except Exception as e:
        logger.error(f"Edit error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/blend", response_model=ImageResponse)
async def blend_images(
    base_image: UploadFile = File(...),
    reference_images: List[UploadFile] = File(default=[]),
    prompt: str = Form(...),
):
    """Blend multiple images together"""
    try:
        start_time = time.time()
        
        # Save base image
        base_content = await base_image.read()
        base_path = await image_service.save_upload_file(
            base_content, f"base_{base_image.filename}"
        )
        
        # Save reference images
        ref_paths = []
        for ref_image in reference_images:
            ref_content = await ref_image.read()
            ref_path = await image_service.save_upload_file(
                ref_content, f"ref_{ref_image.filename}"
            )
            ref_paths.append(ref_path)
        
        # Blend images
        output_path = await image_service.blend_images(
            base_path, ref_paths, prompt
        )
        
        return ImageResponse(
            success=True,
            message="Images blended successfully",
            output_paths=[output_path],
            processing_time=time.time() - start_time
        )
    except Exception as e:
        logger.error(f"Blend error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/batch-edit", response_model=ImageResponse)
async def batch_edit(
    images: List[UploadFile] = File(...),
    prompt: str = Form(...),
):
    """Apply same edit to multiple images"""
    try:
        start_time = time.time()
        
        # Save all images
        image_paths = []
        for image in images:
            content = await image.read()
            path = await image_service.save_upload_file(content, image.filename)
            image_paths.append(path)
        
        # Batch edit
        output_paths = await image_service.batch_edit(image_paths, prompt)
        
        return ImageResponse(
            success=True,
            message=f"Batch edited {len(output_paths)} images",
            output_paths=output_paths,
            processing_time=time.time() - start_time
        )
    except Exception as e:
        logger.error(f"Batch edit error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/compare")
async def compare_images(
    image1: UploadFile = File(...),
    image2: UploadFile = File(...),
):
    """Compare two images"""
    try:
        start_time = time.time()
        
        # Save images
        content1 = await image1.read()
        content2 = await image2.read()
        
        path1 = await image_service.save_upload_file(content1, image1.filename)
        path2 = await image_service.save_upload_file(content2, image2.filename)
        
        # Compare
        result = await image_service.compare_images(path1, path2)
        
        return {
            "success": True,
            "comparison": result,
            "processing_time": time.time() - start_time
        }
    except Exception as e:
        logger.error(f"Compare error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/style-transfer", response_model=ImageResponse)
async def style_transfer(
    content_image: UploadFile = File(...),
    style_image: UploadFile = File(...),
    prompt: str = Form(""),
):
    """Apply style from one image to another"""
    try:
        start_time = time.time()
        
        # Save images
        content_content = await content_image.read()
        style_content = await style_image.read()
        
        content_path = await image_service.save_upload_file(
            content_content, f"content_{content_image.filename}"
        )
        style_path = await image_service.save_upload_file(
            style_content, f"style_{style_image.filename}"
        )
        
        # Apply style transfer
        output_path = await image_service.style_transfer(
            content_path, style_path, prompt
        )
        
        return ImageResponse(
            success=True,
            message="Style transferred successfully",
            output_paths=[output_path],
            processing_time=time.time() - start_time
        )
    except Exception as e:
        logger.error(f"Style transfer error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/download/{filename}")
async def download_file(filename: str):
    """Download generated image"""
    file_path = f"outputs/{filename}"
    if os.path.exists(file_path):
        return FileResponse(file_path)
    else:
        raise HTTPException(status_code=404, detail="File not found")

@app.get("/list-outputs")
async def list_outputs():
    """List all generated outputs"""
    outputs_dir = Path("outputs")
    files = []
    for file in outputs_dir.glob("*.png"):
        files.append({
            "filename": file.name,
            "size": file.stat().st_size,
            "created": file.stat().st_ctime
        })
    return {"outputs": files}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)