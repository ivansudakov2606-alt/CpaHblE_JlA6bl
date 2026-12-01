from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
import imageio.v2 as imageio

import lightFunctions as light


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
PLOTS = ROOT / "plots"
PLOTS.mkdir(exist_ok=True)

print("1 — посмотреть фотографию и проверить обрезку")
print("2 — посмотреть график калибровочных пиков")
print("3 — выполнить калибровку и построить все графики")

mode = input("Введите номер действия: ").strip()

if mode not in ["1", "2", "3"]:
    raise SystemExit("Нужно ввести 1, 2 или 3")

mercury_file = DATA / "white-mercury.png"

if not mercury_file.exists():
    raise SystemExit("Сначала сделайте снимок с именем white-mercury")


if mode == "1":
    photo = light.straighten(imageio.imread(mercury_file))

    plt.figure(figsize=(12, 7))
    plt.imshow(np.clip(photo, 0, 255).astype(np.uint8))

    plt.axhline(light.ROWS.start, color="red")
    plt.axhline(light.ROWS.stop, color="red")
    plt.axvline(light.COLS.start, color="red")
    plt.axvline(light.COLS.stop, color="red")

    plt.title("Проверьте положение спектра внутри красных линий")
    plt.xlabel("Столбец фотографии")
    plt.ylabel("Строка фотографии")
    plt.show()

    raise SystemExit


mercury = light.readIntensity(
    mercury_file,
    PLOTS / "mercury.png",
    "Ртутная лампа",
    "Белый лист",
)

photo = light.straighten(imageio.imread(mercury_file))
rgb = photo[light.ROWS, light.COLS, :3].mean(axis=1)

plt.figure(figsize=(11, 5))

plt.plot(rgb[:, 0], color="red", label="R")
plt.plot(rgb[:, 1], color="green", label="G")
plt.plot(rgb[:, 2], color="blue", label="B")
plt.plot(mercury, color="black", label="Общая яркость")

plt.title("Найдите четыре опорных пика")
plt.xlabel("Относительный номер пикселя")
plt.ylabel("Яркость, отн. ед.")
plt.grid()
plt.legend()
plt.tight_layout()
plt.savefig(PLOTS / "mercury-peaks.png", dpi=200)

print("Посмотрите номера пикселей четырёх пиков.")
print("Чтобы продолжить, закройте окно графика.")

plt.show()

if mode == "2":
    raise SystemExit


known_wavelengths = np.array([435.8, 487.7, 546.1, 611.6])

pixels = []

for wavelength in known_wavelengths:
    answer = input(f"Номер пикселя для {wavelength} нм: ")
    pixels.append(float(answer.replace(",", ".")))

pixels = np.array(pixels)

if not (np.all(np.diff(pixels) > 0) or np.all(np.diff(pixels) < 0)):
    raise SystemExit(
        "Номера должны возрастать от синего к красному. "
        "Проверьте пики и ориентацию снимка."
    )

if pixels.min() < 0 or pixels.max() > len(mercury) - 1:
    raise SystemExit("Номер пикселя выходит за пределы спектра")

fit = np.polyfit(pixels, known_wavelengths, 1)

numbers = np.arange(len(mercury))
wavelengths = np.polyval(fit, numbers)

print(
    f"Калибровка: длина волны = "
    f"{fit[0]:.6f} * пиксель + {fit[1]:.6f}"
)

print("Отклонения опорных линий, нм:")
print(known_wavelengths - np.polyval(fit, pixels))

np.savetxt(
    PLOTS / "calibration.csv",
    np.column_stack((pixels, known_wavelengths)),
    delimiter=",",
    header="pixel,wavelength_nm",
    comments="",
)

formula = (
    f"wavelength_nm = {fit[0]:.8f} * pixel "
    f"+ {fit[1]:.8f}\n"
)

(PLOTS / "calibration.txt").write_text(formula, encoding="utf-8")

plt.figure(figsize=(9, 5))

plt.scatter(pixels, known_wavelengths, label="Опорные линии")
plt.plot(
    numbers,
    wavelengths,
    label=f"λ = {fit[0]:.3f} n + {fit[1]:.2f}",
)

plt.xlabel("Относительный номер пикселя")
plt.ylabel("Длина волны, нм")
plt.title("Калибровка спектрометра")
plt.grid()
plt.legend()
plt.tight_layout()
plt.savefig(PLOTS / "calibration.png", dpi=200)
plt.close()

if input("Enter - только калибровка, 1 - продолжить обработку: ").strip() != "1": 
    raise SystemExit
names = ["white", "red", "yellow", "green", "blue"]
labels = ["Белый", "Красный", "Жёлтый", "Зелёный", "Синий"]
colors = ["white", "red", "yellow", "green", "blue"]

for name in names:
    file = DATA / (name + "-tungsten.png")

    if not file.exists():
        raise SystemExit("Не хватает снимка: " + file.name)

intensities = []

for name, label in zip(names, labels):
    intensity = light.readIntensity(
        DATA / (name + "-tungsten.png"),
        PLOTS / (name + "-spectrum.png"),
        "Лампа накаливания",
        label + " лист",
    )

    intensities.append(intensity)

intensities = np.array(intensities)

np.savetxt(
    PLOTS / "intensities.csv",
    np.column_stack((wavelengths, intensities.T)),
    delimiter=",",
    header="wavelength_nm,white,red,yellow,green,blue",
    comments="",
)

plt.figure(figsize=(10, 5))
plt.gca().set_facecolor("lightgrey")

for intensity, label, color in zip(intensities, labels, colors):
    plt.plot(wavelengths, intensity, color=color, label=label)

plt.xlabel("Длина волны, нм")
plt.ylabel("Яркость, отн. ед.")
plt.title("Свет, отражённый от пяти листов")
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig(PLOTS / "intensities.png", dpi=200)


white = intensities[0]

valid = (
    (wavelengths >= 430)
    & (wavelengths <= 650)
    & (white >= 1)
)

if not np.any(valid):
    raise SystemExit("Нет пригодных точек. Проверьте снимки и калибровку.")

albedos = np.full(intensities.shape, np.nan)

for i in range(len(names)):
    albedos[i, valid] = intensities[i, valid] / white[valid]

np.savetxt(
    PLOTS / "albedos.csv",
    np.column_stack((wavelengths[valid], albedos[:, valid].T)),
    delimiter=",",
    header="wavelength_nm,white,red,yellow,green,blue",
    comments="",
)

plt.figure(figsize=(10, 5))
plt.gca().set_facecolor("lightgrey")

for albedo, label, color in zip(albedos, labels, colors):
    plt.plot(wavelengths, albedo, color=color, label=label)

plt.xlim(430, 650)
plt.xlabel("Длина волны, нм")
plt.ylabel("Альбедо относительно белого листа")
plt.title("Зависимость альбедо от длины волны")
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig(PLOTS / "albedos.png", dpi=200)

print("Графики и таблицы сохранены:", PLOTS)

plt.show()