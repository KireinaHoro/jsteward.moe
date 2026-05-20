from pathlib import Path
from PIL import Image, ImageOps


def thumbnail_dimensions(width: int, height: int, max_width: int) -> tuple[int, int]:
    if width <= max_width:
        return width, height

    ratio = max_width / width
    return max_width, int(height * ratio)


def gen_thumbnail(
    inputdir: Path,
    outputdir: Path,
    src: str,
    max_width: int,
    quality: int = 50,
) -> str:
    """
    Ensure a resized AVIF version exists in the output directory.

    Parameters:
        inputdir  - Pelican PATH (content root)
        outputdir - Pelican OUTPUT_PATH
        src       - image src relative to site root (e.g. /images/foo.avif)
        max_width - max width of generated image
        quality   - AVIF encoding quality (lower = smaller)

    Returns:
        New src path (relative to site root)
    """

    # Remove leading slash if present
    rel_src = src.lstrip("/")

    input_path = inputdir / rel_src
    output_path = outputdir / rel_src

    if not input_path.exists():
        raise FileNotFoundError(f"Missing source image: {input_path}")

    # Build resized filename
    stem = input_path.stem
    resized_name = f"{stem}-{max_width}.avif"

    resized_rel = str(Path(rel_src).with_name(resized_name))
    resized_output_path = outputdir / resized_rel

    print(f'... thumbnail: {resized_rel}')

    # If already exists, don’t regenerate
    if resized_output_path.exists():
        return "/" + resized_rel

    resized_output_path.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(input_path) as im:
        im = ImageOps.exif_transpose(im)  # some pictures has exif rotation
        width, height = im.size
        new_width, new_height = thumbnail_dimensions(width, height, max_width)

        if width <= max_width:
            # Just copy original
            im.save(resized_output_path, format="AVIF", quality=quality)
        else:
            resized = im.resize((new_width, new_height), Image.LANCZOS)
            resized.save(resized_output_path, format="AVIF", quality=quality)

    return "/" + resized_rel


def profile_image_getter(
    inputdir: str | Path,
    outputdir: str | Path,
    src: str = "/images/profile.avif",
    widths: tuple[int, ...] = (320, 500),
):
    inputdir = Path(inputdir)
    outputdir = Path(outputdir)

    def get_profile_image():
        with Image.open(inputdir / src.lstrip("/")) as img:
            width, height = img.size

        thumbs = []
        for max_width in widths:
            thumb_src = gen_thumbnail(
                inputdir=inputdir,
                outputdir=outputdir,
                src=src,
                max_width=max_width,
                quality=50,
            )
            generated_width, _ = thumbnail_dimensions(width, height, max_width)
            thumbs.append({
                "src": thumb_src,
                "width": generated_width,
            })

        thumb_width, thumb_height = thumbnail_dimensions(width, height, widths[-1])
        return {
            "full": src,
            "src": thumbs[-1]["src"],
            "srcset": ", ".join(
                f"{thumb['src']} {thumb['width']}w" for thumb in thumbs),
            "sizes": "(max-width: 768px) 50vw, 25vw",
            "thumb_width": thumb_width,
            "thumb_height": thumb_height,
            "width": width,
            "height": height,
        }

    return get_profile_image
