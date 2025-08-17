import argparse
import os
import textwrap
from PIL import Image, ImageDraw, ImageFont

def resize_and_crop_image(image_path, output_size=(1200, 600)):
    """
    Resizes and crops an image to fit the output size, maintaining aspect ratio.
    """
    img = Image.open(image_path)
    original_width, original_height = img.size
    target_width, target_height = output_size

    original_aspect = original_width / original_height
    target_aspect = target_width / target_height

    if original_aspect > target_aspect:
        # Image is wider than target
        new_height = target_height
        new_width = int(new_height * original_aspect)
        img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # Crop the width
        left = (new_width - target_width) / 2
        top = 0
        right = left + target_width
        bottom = new_height
        img = img.crop((left, top, right, bottom))
    else:
        # Image is taller than target
        new_width = target_width
        new_height = int(new_width / original_aspect)
        img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # Crop the height
        left = 0
        top = (new_height - target_height) / 2
        right = new_width
        bottom = top + target_height
        img = img.crop((left, top, right, bottom))

    return img

def get_font(font_path, fallback_size):
    """
    Tries to load a font from the given path, falls back to default font.
    """
    try:
        if font_path and os.path.exists(font_path):
            return ImageFont.truetype(font_path, fallback_size)
    except Exception:
        pass
    # If font path is not provided or font not found, try to load a default font
    try:
        return ImageFont.truetype("DejaVuSans.ttf", fallback_size)
    except IOError:
        return ImageFont.load_default()


def get_optimal_font_size(text, font_path, image_width, image_height, draw):
    """
    Finds the optimal font size to fit the text within the given dimensions.
    """
    font_size = 100  # Start with a large font size
    while font_size > 10:
        font = get_font(font_path, font_size)
        try:
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            if text_width < image_width and text_height < image_height:
                return font_size
        except Exception:
            # Handle cases where textbbox might fail for certain characters or fonts
            pass
        font_size -= 2
    return font_size

def draw_text_on_image(img, title, description, location='left'):
    """
    Draws title and description on the image.
    """
    draw = ImageDraw.Draw(img)
    width, height = img.size

    # Define text areas based on location
    if location == 'left':
        text_area_width = int(width * 0.4)
        text_x = int(width * 0.05)
    elif location == 'right':
        text_area_width = int(width * 0.4)
        text_x = int(width * 0.55)
    else: # center
        text_area_width = int(width * 0.6)
        text_x = int(width * 0.2)

    # Title
    title_font_path = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    title_font_size = get_optimal_font_size(title, title_font_path, text_area_width, height * 0.2, draw)
    title_font = get_font(title_font_path, title_font_size)

    # Description
    desc_font_path = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    wrapped_desc = textwrap.fill(description, width=40)
    desc_font_size = get_optimal_font_size(wrapped_desc, desc_font_path, text_area_width, height * 0.6, draw)
    desc_font = get_font(desc_font_path, desc_font_size)

    # Positioning
    title_y = int(height * 0.2)
    desc_y = int(height * 0.4)

    # Draw text
    draw.text((text_x, title_y), title, font=title_font, fill="white")
    draw.text((text_x, desc_y), wrapped_desc, font=desc_font, fill="white")

    return img

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Generate a banner for an article.')
    parser.add_argument('image_file', type=str, help='Path to the input image file.')
    parser.add_argument('title', type=str, help='The title of the article.')
    parser.add_argument('description', type=str, help='The description of the article.')
    parser.add_argument('--location', type=str, default='left', choices=['left', 'center', 'right'], help='Location of the text.')
    args = parser.parse_args()

    # Process the image
    img = resize_and_crop_image(args.image_file)

    # Add text to the image
    img_with_text = draw_text_on_image(img, args.title, args.description, args.location)

    # Save the output image
    output_filename = os.path.splitext(args.image_file)[0] + '_banner.jpg'
    img_with_text.save(output_filename)

    print(f"Banner saved to {output_filename}")
