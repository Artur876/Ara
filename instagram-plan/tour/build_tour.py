"""Склеивает три части экскурсии по квартире в один ролик, добавляет текст и спокойную музыку.

Использование:
    python3 build_tour.py <часть1.mov> <часть2.mov> <часть3.mov> <музыка.wav> <выход.mp4>

Текст на кадрах задан ниже в TEXTS, его можно поправить и пересобрать.
Исходный звук заменяется спокойной музыкой.
"""
import subprocess
import sys

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# (текст, начало_с, конец_с, позиция, размер)
# Затираем логотип CapCut в левом верхнем углу (720x1280): x, y, ширина, высота.
DELOGO = "delogo=x=30:y=30:w=210:h=60"

TEXTS = [
    ("Заглядываем внутрь", 0.0, 3.5, "top", 52),
    ("Айдин · Риэлтор", 0.0, 71.4, "bottomleft", 34),
    ("Цена и адрес — в директе", 65.5, 71.4, "bottom", 40),
]


def drawtext(text, start, end, pos, size):
    if pos == "top":
        x, y = "(w-text_w)/2", "h*0.12"
    elif pos == "bottom":
        x, y = "(w-text_w)/2", "h*0.84"
    else:  # bottomleft
        x, y = "54", "h-120"
    font = FONT if pos in ("top", "bottom") else FONT_REG
    return (
        f"drawtext=fontfile={font}:text='{text}':fontsize={size}:fontcolor=white"
        f":box=1:boxcolor=black@0.45:boxborderw=22"
        f":x={x}:y={y}:enable='between(t,{start},{end})'"
    )


def main():
    if len(sys.argv) != 6:
        print(__doc__)
        sys.exit(1)
    p1, p2, p3, music, out = sys.argv[1:]

    vf_text = ",".join(drawtext(*t) for t in TEXTS)
    # Все три части: 720x1280, 30 fps, поэтому склейка без масштабирования.
    fc = (
        "[0:v][1:v][2:v]concat=n=3:v=1:a=0[v];"
        f"[v]{DELOGO},{vf_text}[vout]"
    )
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", p1, "-i", p2, "-i", p3, "-i", music,
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "3:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart",
        "-shortest", out,
    ]
    subprocess.run(cmd, check=True)
    print("ok", out)


if __name__ == "__main__":
    main()
