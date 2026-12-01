from pathlib import Path
import subprocess
import imageio.v2 as imageio


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

name = input("Имя снимка без .png: ").strip()
shutter = int(input("Выдержка в микросекундах, например 50000: "))

if not name or Path(name).name != name:
    raise SystemExit("Введите имя снимка без пути к папке")

if shutter <= 0:
    raise SystemExit("Выдержка должна быть положительной")

file = DATA / (name + ".png")

subprocess.run(
    [
        "raspistill",
        "-n",
        "-t", "1000",
        "-w", "2560",
        "-h", "1440",
        "-rot", "180",
        "-ss", str(shutter),
        "-ISO", "100",
        "-awb", "off",
        "-awbg", "1.5,1.5",
        "-e", "png",
        "-o", str(file),
    ],
    check=True,
)

settings = (
    f"Выдержка: {shutter} мкс\n"
    "ISO: 100\n"
    "Баланс белого: ручной\n"
    "Усиления R и B: 1.5, 1.5\n"
    "Размер: 2560 x 1440\n"
    "Поворот: 180 градусов\n"
)

settings_file = DATA / (name + "-settings.txt")
settings_file.write_text(settings, encoding="utf-8")

photo = imageio.imread(file)[:, :, :3]
top = photo.max(axis=(0, 1))

print(f"Максимумы: R = {top[0]}, G = {top[1]}, B = {top[2]}")

if top.max() == 255:
    print("Есть пересвет. Уменьшите выдержку.")
elif top.max() < 150:
    print("Если это белый лист, можно увеличить выдержку.")
elif top.max() > 220:
    print("Если это белый лист, желательно уменьшить выдержку.")
else:
    print("Максимум находится в диапазоне 150–220.")

print("Снимок сохранён:", file)
