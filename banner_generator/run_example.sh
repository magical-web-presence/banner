#!/bin/bash

# Create a sample image if it doesn't exist
if [ ! -f "sample_image.jpg" ]; then
    python3 -c "from PIL import Image; img = Image.new('RGB', (800, 600), color = 'red'); img.save('sample_image.jpg')"
fi

python3 generator.py \
    "sample_image.jpg" \
    "A Beautiful Cityscape" \
    "This is a banner generated from a sample image. The text is placed on the left side of the image." \
    --location "left"
