from PIL import Image

def remove_black_bg(input_path, output_path):
    img = Image.open(input_path).convert("RGBA")
    data = img.getdata()
    
    new_data = []
    for item in data:
        # Get luminance
        r, g, b, a = item
        # If it's very dark (almost black), make it transparent, but smooth it out
        luminance = (0.299*r + 0.587*g + 0.114*b)
        
        # A simple curve to map luminance to alpha
        # 0 luminance -> 0 alpha, 255 luminance -> 255 alpha
        # We can increase the contrast of the alpha channel so bright colors stay opaque
        alpha = int(min(255, luminance * 1.5))
        
        if r < 15 and g < 15 and b < 15:
            new_data.append((r, g, b, 0))
        else:
            new_data.append((r, g, b, alpha))
            
    img.putdata(new_data)
    img.save(output_path, "PNG")

remove_black_bg("frontend/public/logo.jpg", "frontend/public/logo.png")
