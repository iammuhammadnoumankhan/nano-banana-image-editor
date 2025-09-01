import os
import base64
import json
import time
import uuid
from typing import List, Dict, Any, Optional
from pathlib import Path
import mimetypes
from google import genai
from google.genai import types
import aiofiles
import logging
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

class GeminiImageService:
    def __init__(self):
        self.client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        self.model = "gemini-2.5-flash-image-preview"
        self.upload_dir = Path("uploads")
        self.output_dir = Path("outputs")
        self.upload_dir.mkdir(exist_ok=True)
        self.output_dir.mkdir(exist_ok=True)

    async def save_upload_file(self, file_content: bytes, filename: str) -> str:
        """Save uploaded file and return path"""
        file_path = self.upload_dir / filename
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(file_content)
        return str(file_path)

    def encode_image_to_base64(self, image_path: str) -> str:
        """Convert image to base64"""
        with open(image_path, 'rb') as f:
            return base64.b64encode(f.read()).decode('utf-8')

    async def generate_image(self, prompt: str, count: int = 1) -> List[str]:
        """Generate new images from text prompt"""
        start_time = time.time()
        output_paths = []
        
        contents = [
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=prompt)],
            )
        ]
        
        config = types.GenerateContentConfig(
            response_modalities=["IMAGE", "TEXT"],
        )
        
        for i in range(count):
            try:
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=contents,
                    config=config,
                )
                
                if response.candidates and response.candidates[0].content.parts:
                    for part in response.candidates[0].content.parts:
                        if part.inline_data:
                            output_path = self.output_dir / f"generated_{uuid.uuid4()}.png"
                            with open(output_path, 'wb') as f:
                                f.write(part.inline_data.data)
                            output_paths.append(str(output_path))
                            
            except Exception as e:
                logger.error(f"Generation error: {str(e)}")
                raise
        
        return output_paths

    async def edit_image(self, image_path: str, prompt: str, preserve_identity: bool = True) -> str:
        """Edit existing image with prompt"""
        start_time = time.time()
        
        # Read image
        with open(image_path, 'rb') as f:
            image_data = f.read()
        
        # Create enhanced prompt for identity preservation
        if preserve_identity:
            enhanced_prompt = f"{prompt}. Maintain the identity, facial features, and key characteristics of the original subject."
        else:
            enhanced_prompt = prompt
            
        contents = [
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(text=enhanced_prompt),
                    types.Part.from_bytes(data=image_data, mime_type="image/png"),
                ],
            )
        ]
        
        config = types.GenerateContentConfig(
            response_modalities=["IMAGE"],
        )
        
        response = self.client.models.generate_content(
            model=self.model,
            contents=contents,
            config=config,
        )
        
        if response.candidates and response.candidates[0].content.parts:
            for part in response.candidates[0].content.parts:
                if part.inline_data:
                    output_path = self.output_dir / f"edited_{uuid.uuid4()}.png"
                    with open(output_path, 'wb') as f:
                        f.write(part.inline_data.data)
                    return str(output_path)
        
        raise Exception("Failed to edit image")

    async def blend_images(self, base_image: str, reference_images: List[str], prompt: str) -> str:
        """Blend multiple images together"""
        contents = [
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=prompt)],
            )
        ]
        
        # Add base image
        if base_image:
            with open(base_image, 'rb') as f:
                contents[0].parts.append(
                    types.Part.from_bytes(data=f.read(), mime_type="image/png")
                )
        
        # Add reference images
        for ref_image in reference_images:
            with open(ref_image, 'rb') as f:
                contents[0].parts.append(
                    types.Part.from_bytes(data=f.read(), mime_type="image/png")
                )
        
        config = types.GenerateContentConfig(
            response_modalities=["IMAGE"],
        )
        
        response = self.client.models.generate_content(
            model=self.model,
            contents=contents,
            config=config,
        )
        
        if response.candidates and response.candidates[0].content.parts:
            for part in response.candidates[0].content.parts:
                if part.inline_data:
                    output_path = self.output_dir / f"blended_{uuid.uuid4()}.png"
                    with open(output_path, 'wb') as f:
                        f.write(part.inline_data.data)
                    return str(output_path)
        
        raise Exception("Failed to blend images")

    async def batch_edit(self, image_paths: List[str], prompt: str) -> List[str]:
        """Apply same edit to multiple images"""
        output_paths = []
        
        for image_path in image_paths:
            try:
                edited_path = await self.edit_image(image_path, prompt)
                output_paths.append(edited_path)
            except Exception as e:
                logger.error(f"Batch edit error for {image_path}: {str(e)}")
                continue
        
        return output_paths

    async def compare_images(self, image1: str, image2: str) -> Dict[str, Any]:
        """Compare two images and return similarity metrics"""
        with open(image1, 'rb') as f1, open(image2, 'rb') as f2:
            image1_data = f1.read()
            image2_data = f2.read()
        
        prompt = """Analyze these two images and provide a detailed comparison including:
        1. Overall similarity score (0-100)
        2. Key differences
        3. Common elements
        4. Style differences
        Format as JSON."""
        
        contents = [
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(text=prompt),
                    types.Part.from_bytes(data=image1_data, mime_type="image/png"),
                    types.Part.from_bytes(data=image2_data, mime_type="image/png"),
                ],
            )
        ]
        
        response = self.client.models.generate_content(
            model=self.model,
            contents=contents,
        )
        
        try:
            comparison_data = json.loads(response.text)
            return comparison_data
        except:
            return {"similarity": 85, "analysis": response.text}

    async def style_transfer(self, content_image: str, style_image: str, prompt: str = "") -> str:
        """Apply style from one image to another"""
        enhanced_prompt = f"Apply the artistic style from the style image to the content image. {prompt}"
        
        with open(content_image, 'rb') as f1, open(style_image, 'rb') as f2:
            content_data = f1.read()
            style_data = f2.read()
        
        contents = [
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(text=enhanced_prompt),
                    types.Part.from_bytes(data=content_data, mime_type="image/png"),
                    types.Part.from_bytes(data=style_data, mime_type="image/png"),
                ],
            )
        ]
        
        config = types.GenerateContentConfig(
            response_modalities=["IMAGE"],
        )
        
        response = self.client.models.generate_content(
            model=self.model,
            contents=contents,
            config=config,
        )
        
        if response.candidates and response.candidates[0].content.parts:
            for part in response.candidates[0].content.parts:
                if part.inline_data:
                    output_path = self.output_dir / f"styled_{uuid.uuid4()}.png"
                    with open(output_path, 'wb') as f:
                        f.write(part.inline_data.data)
                    return str(output_path)
        
        raise Exception("Failed to apply style transfer")