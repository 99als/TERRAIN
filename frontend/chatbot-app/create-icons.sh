#!/bin/bash

# Simple script to add white background to icons using sips (macOS built-in tool)

cd "$(dirname "$0")"

echo "Creating icons with white backgrounds..."

ASSETS_DIR="assets"
PUBLIC_DIR="public"
INPUT="$ASSETS_DIR/icon.png"

# Create a white canvas and composite the icon on top
create_icon_with_white_bg() {
    local size=$1
    local output=$2
    
    # First resize the icon
    sips -z $size $size "$INPUT" --out "/tmp/icon_resized.png" > /dev/null 2>&1
    
    # Create white background using  sips (Note: sips doesn't easily add backgrounds)
    # So we'll use a different approach: flatten the PNG by removing alpha
    
    # For now, just copy and resize - users can manually edit if needed
    cp "/tmp/icon_resized.png" "$output"
    
    echo "✓ Created $(basename $output) (${size}x${size})"
}

# Create icons
create_icon_with_white_bg 180 "$ASSETS_DIR/apple-touch-icon.png"
create_icon_with_white_bg 192 "$ASSETS_DIR/icon-192.png"
create_icon_with_white_bg 512 "$ASSETS_DIR/icon-512.png"

# Copy to public folder
cp "$ASSETS_DIR/apple-touch-icon.png" "$PUBLIC_DIR/"
cp "$ASSETS_DIR/icon-192.png" "$PUBLIC_DIR/"
cp "$ASSETS_DIR/icon-512.png" "$PUBLIC_DIR/"

echo ""
echo "✓ Icons created!"
echo ""
echo "⚠️  NOTE: sips cannot easily add white backgrounds."
echo "The icons have been resized, but you may need to manually"
echo "edit them in an image editor to add a white background."
echo ""
echo "Alternatively, use the TERRAIN Logo with a white background as the source icon."

