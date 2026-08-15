import base64
import struct
import zlib

from .writer import ItineraryArtifact


def generate_scene_prompt(itinerary_markdown: str) -> str:
    lines = [line.strip() for line in itinerary_markdown.splitlines() if line.strip()]
    if not lines:
        return "A scenic travel photo showcasing a calm travel itinerary mood."

    summary_lines = []
    for line in lines:
        if line.startswith("- "):
            summary_lines.append(line[2:])
            if len(summary_lines) >= 2:
                break

    if summary_lines:
        prompt = "; ".join(summary_lines[:2])
    else:
        prompt = lines[0]

    prompt = prompt.replace("[", "(").replace("]", ")")
    prompt = prompt.replace("http://", "").replace("https://", "")
    prompt = prompt.replace("create", "").replace("generate", "").strip()
    if not prompt.endswith("."):
        prompt += "."
    if len(prompt.split()) > 30:
        prompt = "A rich travel scene emphasizing local culture and relaxed exploration."

    return prompt


def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    chunk = chunk_type + data
    return struct.pack(
        ">I", len(data)
    ) + chunk + struct.pack(
        ">I", zlib.crc32(chunk) & 0xFFFFFFFF
    )


def create_placeholder_png(width: int = 1536, height: int = 1024) -> bytes:
    import math

    header = b"\x89PNG\r\n\x1a\n"
    ihdr = struct.pack(
        ">IIBBBBB",
        width,
        height,
        8,
        2,
        0,
        0,
        0,
    )

    def _clamp(value: int) -> int:
        return max(0, min(255, value))

    sun_center_x = int(width * 0.75)
    sun_center_y = int(height * 0.25)
    sun_radius = int(min(width, height) * 0.10)
    path_center_x = width / 2
    path_base_width = width * 0.18
    path_top_width = width * 0.02
    path_top_y = int(height * 0.45)

    rows = []
    for y in range(height):
        sky_progress = y / height
        if sky_progress < 0.4:
            r = int(40 + sky_progress * 120)
            g = int(110 + sky_progress * 80)
            b = int(190 + sky_progress * 40)
        else:
            r = int(120 + (sky_progress - 0.4) * 40)
            g = int(160 + (sky_progress - 0.4) * 30)
            b = int(200 + (sky_progress - 0.4) * 10)

        row = bytearray()
        row.append(0)
        for x in range(width):
            rx, gx, bx = r, g, b

            dx_sun = x - sun_center_x
            dy_sun = y - sun_center_y
            if dx_sun * dx_sun + dy_sun * dy_sun < sun_radius * sun_radius:
                rx = _clamp(255 - int(dy_sun * 0.2))
                gx = _clamp(190 - int(dy_sun * 0.15))
                bx = _clamp(110 + int(dy_sun * 0.1))

            hill1 = int(height * 0.60 + math.sin((x / width) * 2.8 * math.pi) * height * 0.05)
            if y > hill1:
                rx, gx, bx = 45, 110, 75

            hill2 = int(height * 0.68 + math.sin((x / width) * 4.6 * math.pi + 1.1) * height * 0.04)
            if y > hill2:
                rx, gx, bx = 70, 140, 85

            if y > int(height * 0.55):
                path_progress = (y - path_top_y) / max(1, height - path_top_y)
                path_width = path_top_width + (path_base_width - path_top_width) * min(1.0, path_progress)
                if abs(x - path_center_x) < path_width * (1 - path_progress * 0.8):
                    rx, gx, bx = 180, 150, 100

            row.extend([_clamp(rx), _clamp(gx), _clamp(bx)])
        rows.append(bytes(row))

    compressed = zlib.compress(b"".join(rows), level=9)
    png = header + _png_chunk(b"IHDR", ihdr) + _png_chunk(b"IDAT", compressed) + _png_chunk(b"IEND", b"")
    return png


def create_image_base64(scene_prompt: str) -> str:
    png_bytes = create_placeholder_png()
    return base64.b64encode(png_bytes).decode("ascii")


def create_image_artifact(itinerary: ItineraryArtifact) -> dict[str, str]:
    prompt = generate_scene_prompt(itinerary.markdown)
    image_b64 = create_image_base64(prompt)
    return {
        "image_prompt": prompt,
        "image_base64": image_b64,
        "image_mime_type": "image/png",
    }
