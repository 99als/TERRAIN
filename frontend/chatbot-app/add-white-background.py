#!/usr/bin/env python3
"""
Add white background to PNG images with transparency
"""
import sys
import os

try:
    from PIL import Image
except ImportError:
    print("Installing Pillow...")
    os.system(f"{sys.executable} -m pip install --quiet Pillow")
    from PIL import Image

def add_white_background(input_path, output_path, size=None):
    """Add white background to image with transparency"""
    # Open the image
    img = Image.open(input_path)
    
    # Resize if size specified
    if size:
        img = img.resize((size, size), Image.Resampling.LANCZOS)
    
    # Create white background
    if img.mode in ('RGBA', 'LA') or (img.mode == 'P' and 'transparency' in img.info):
        # Create white background
        background = Image.new('RGB', img.size, (255, 255, 255))
        
        # Convert to RGBA if needed
        if img.mode == 'P':
            img = img.convert('RGBA')
        
        # Paste image on white background
        if img.mode == 'RGBA':
            background.paste(img, mask=img.split()[3])
        else:
            background.paste(img)
        
        img = background
    else:
        # Already RGB, just ensure it's RGB
        img = img.convert('RGB')
    
    # Save with white background
    img.save(output_path, 'PNG')
    print(f"✓ Created {output_path} ({size}x{size})" if size else f"✓ Created {output_path}")

if __name__ == '__main__':
    base_dir = os.path.dirname(os.path.abspath(__file__))
    assets_dir = os.path.join(base_dir, 'assets')
    public_dir = os.path.join(base_dir, 'public')
    
    input_icon = os.path.join(assets_dir, 'icon.png')
    
    # Create icons with white backgrounds
    icons = [
        (180, 'apple-touch-icon.png'),
        (192, 'icon-192.png'),
        (512, 'icon-512.png'),
    ]
    
    print("Adding white backgrounds to icons...")
    for size, filename in icons:
        # Save to both assets and public
        assets_path = os.path.join(assets_dir, filename)
        public_path = os.path.join(public_dir, filename)
        
        add_white_background(input_icon, assets_path, size)
        add_white_background(input_icon, public_path, size)
    
    print("\n✓ All icons created with white backgrounds!")
    print("Run 'npm run deploy:hosting' to deploy the changes.")
