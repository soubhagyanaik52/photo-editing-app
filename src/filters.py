from PIL import Image, ImageFilter, ImageOps

def apply_grayscale(image):
    return image.convert("L")

def apply_blur(image):
    return image.filter(ImageFilter.BLUR)

def apply_sharpen(image):
    return image.filter(ImageFilter.SHARPEN)

def apply_sepia(image):
    sepia_image = image.convert("RGB")
    width, height = sepia_image.size
    pixels = sepia_image.load()  # Create the pixel map

    for py in range(height):
        for px in range(width):
            r, g, b = sepia_image.getpixel((px, py))

            tr = int(0.393 * r + 0.769 * g + 0.189 * b)
            tg = int(0.349 * r + 0.686 * g + 0.168 * b)
            tb = int(0.272 * r + 0.534 * g + 0.131 * b)

            if tr > 255:
                tr = 255

            if tg > 255:
                tg = 255

            if tb > 255:
                tb = 255

            pixels[px, py] = (tr, tg, tb)

    return sepia_image

def apply_negative(image):
    return ImageOps.invert(image)