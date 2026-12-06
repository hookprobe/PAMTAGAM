<div align="center">

# PAMTAGAM

**Eight pieces. One crystal. From a toy in your hand to a home on a hill.**

A modular building system by **Andrei Toma**. Eight mirror-twin pieces lock into pods, rings, towers and whole neighbourhoods, at any scale from a 70 mm toy to a 10 m timber house.

![Licence: personal, educational and research use](https://img.shields.io/badge/licence-personal%20%C2%B7%20educational%20%C2%B7%20research-blue)
![Status](https://img.shields.io/badge/status-prototyping-orange)
![Scales](https://img.shields.io/badge/scales-toy%20%C2%B7%20game%20%C2%B7%20home-2E86C1)

![A city of PAMTAGAM homes placed by drone](docs/history/city-by-drone-2022.jpg)

</div>

---

## The idea

Take one block. Cut it with five planes. You get **eight pieces in four mirror-twin pairs**:

| Pair | Role |
|---|---|
| **ESA · SAM** | the body, the house itself |
| **OMO · OSO** | the legs |
| **WEI · CHI** | the wings |
| **FLO · LEX** | the supports |

Those same eight pieces fit together three ways: as a block, a triangular prism or a house-shaped pod.

Pods tile space like a crystal, with no gaps and no overlaps:

- **six pods make a hexagonal ring;**
- **rings stack in mirrored layers;**
- **rings join side by side,** and where two rings meet, four body pieces close into a whole **white house**.

<table>
<tr><th>One ring</th><th>A neighbourhood: 7 rings, 2 layers, 672 pieces</th></tr>
<tr>
<td align="center"><img src="alternative-research/pamtagam-l14h/solidcraft/views/ring_iso.png" height="300" alt="one ring"></td>
<td align="center"><img src="alternative-research/pamtagam-l14h/solidcraft/views/complex_iso.png" height="300" alt="672-piece neighbourhood"></td>
</tr>
</table>

## One geometry, three worlds

| World | What it is |
|---|---|
| 🧩 **Toy** | A construction kit at 1:30. Rounded corner joints, edge rails, 3 mm sticks and clip-in panels. 14 joint types build every piece, and the edges are rounded for safe play. |
| 🎮 **Game** | A BUILD · DEFEND · ATTACK puzzle universe. Grow the house, close its open faces, and spot the mirror twin that *almost* fits before the attackers do. |
| 🏠 **Home** | A full-scale timber house. Each piece is a home-sized module (about 7 m), and modules are placed whole by crane or drone. |

<table>
<tr><th>The original 70 mm toy</th><th>The 1:30 kit with rounded edges</th></tr>
<tr>
<td align="center"><img src="docs/history/toy-70mm-figure.jpg" height="300" alt="70 mm toy"></td>
<td align="center"><img src="alternative-research/pamtagam-l14h/kit-rounded/views/kitA_pod_iso.png" height="300" alt="1:30 rounded kit"></td>
</tr>
</table>

## 🎥 Watch

<table>
<tr><th>PAMTAGAM / Homepod, presented by Andrei Toma (in Romanian 🇷🇴)</th><th>Andrei Toma, CEO Homepod, 1 June 2018</th></tr>
<tr>
<td align="center"><a href="https://www.youtube.com/watch?v=ZUwPGWM_SR0"><img src="https://img.youtube.com/vi/ZUwPGWM_SR0/hqdefault.jpg" height="220" alt="Video in Romanian"></a></td>
<td align="center"><a href="https://www.youtube.com/watch?v=6lc-ZqaM0ns"><img src="https://img.youtube.com/vi/6lc-ZqaM0ns/hqdefault.jpg" height="220" alt="Andrei Toma, CEO Homepod, 1 June 2018"></a></td>
</tr>
</table>

YouTube can add English subtitles: open the video, then **⚙️ Settings → Subtitles/CC → Auto-translate → English**.

## The story so far

| Year | Milestone |
|---|---|
| **2015** | Andrei Toma's London startup, ICDS ARCH LTD, takes new building technology to property developers [6]. |
| **2016** | The system debuts as **Crystallum Reticulatum** ("netted crystal"), "post and beam modular technology", and wins **2nd place at EuroInvent 2016** in Iași [7]. |
| **2017** | The 70 mm toy: eight interlocking pieces, designed for injection moulding and 3D printing. The **HOMEPOD** trademark is filed [8]. |
| **2018** | The Homepod start-up moves from the UK to Romania [1]. It is featured as "the Romanian who builds your house alongside robots" [3], and Inverse writes about **Homepod's flying houses** [4]. The full-scale **First House** is drawn in timber. |
| **2022** | Cities of thousands of modules, placed by drone, are modelled in Blender. |
| **2026** | AI-assisted engineering, described below. The project becomes **PAMTAGAM**. |

The 2026 work in more detail:

- the geometry was corrected so the honeycomb closes exactly;
- the 672-piece complex was proven, with 0 overlaps;
- the pieces were re-cut so 14 joint types build every piece;
- every edge was rounded;
- a 268-part kit was fit-checked;
- the game design began.

The full history, with sources, is in **[docs/HISTORY.md](docs/HISTORY.md)**.

## By the numbers

- **8** pieces, **4** mirror-twin pairs, **1** block of 4.47 × 10.85 × 7.74 m at full scale.
- **0** gaps and **0** overlaps in a 672-piece complex.
- **14** joint types build every piece, down from 24 corner shapes in the original cut.
- **6** rail profiles cover every edge of the kit.
- **300 mm** rounded edges at full scale, which is 10 mm at 1:30.
- **268** kit parts per pod, fit-checked with **0** clashes.

## What's in this repository

| Folder | What you'll find |
|---|---|
| `generator/` | The exact mathematical model of the eight pieces and how they grow |
| `solidcraft/` | Parametric CAD: the master, the 672-piece complex, the first 1:30 kit |
| `alternative-research/` | The 14-joint geometry (L14H), the rounded master and the current rounded kit |
| `game/` | Geometry data and the first browser prototype for the puzzle game |
| `print/` | Printable parts of the first kit |
| `docs/` | Findings, fit reports, history |

The CAD is built and checked in [SolidCraft](https://solidcraft.io). The models are in Python (numpy, scipy, manifold3d, trimesh).

## Roadmap

- [x] Corrected geometry and a proven honeycomb
- [x] 14-joint re-cut that keeps the house
- [x] Rounded-edge 1:30 kit, fit-checked
- [ ] First printed pod
- [ ] Snap-in panels
- [ ] Toy safety testing (EN71 / ASTM F963)
- [ ] Browser game vertical slice
- [ ] Full-scale module connectors and a structural check

## Licence

PAMTAGAM is **source-available and free for personal, educational and research use**. It is not open source. It is published under the **PAMTAGAM Personal, Educational & Research Licence 1.1** ([LICENSE](LICENSE), see also [NOTICE](NOTICE)), which covers the code, the generator and SolidCraft scripts, the CAD and print files, the game and the documentation.

- **At home:** run it, play it, study it, 3D-print it for yourself and change your own private copy.
- **In education and research:** schools, universities, museums and public institutions may use it free of charge, and may give unchanged official copies to their own students and staff, together with the `Required Notice:` line from [NOTICE](NOTICE).
- **Contributing:** you may fork this repository on GitHub to prepare a fix or improvement and send it back as a pull request.
- **Not allowed:** sharing or publishing changed versions or generated model files, and selling objects made from the designs.
- **Commercial use needs a licence:** manufacturing, kit sales, architectural builds, paid training or commercial products. See [COMMERCIAL.md](COMMERCIAL.md).

**Trademarks:** the licence covers the files, not the names. "PAMTAGAM" and the logo, and the registered HOMEPOD trademark (OSIM no. 155531), are not licensed for use as a brand. You can build the designs for yourself; the names are not yours to use on a product.

**Safety:** physical products made from these files are not certified toys or building products. Anyone who makes them is responsible for testing them before use or sale (for example EN71 / ASTM F963 for toys).

## Support PAMTAGAM ❤️

PAMTAGAM is free for home and educational use. If you build it, learn from it or teach with it, please **donate** to keep it going:
- **GitHub Sponsors:** use the ❤️ **Sponsor** button at the top of this page;
- **partnerships, workshops or a custom build:** contact Andrei Toma through GitHub ([@homepods](https://github.com/homepods)).

Every donation goes into test prints, safety testing, the game and the first full-scale module.

## References

1. RePatriot, "Andrei Toma, fondatorul Homepod". https://www.repatriot.ro/comunitate/andrei-toma/
2. "Andrei Toma, CEO Homepod / 01 iunie 2018". Video. https://www.youtube.com/watch?v=6lc-ZqaM0ns
3. start-up.ro, "Românul care-ți construiește casa alături de roboți". https://start-up.ro/homepod-cladirea-care-se-proiecteaza-singura/
4. Inverse, "Homepod's Flying Houses Want to Use Blockchain to Move People Between Cities", 20 July 2018. https://www.inverse.com/article/47207-homepod-s-flying-houses-want-to-use-blockchain-to-move-people-between-cities
5. Andrei Toma on Quora. https://www.quora.com/profile/Andrei-Toma-3
6. "London Based Startup Takes Invisible Armour Technology to Property Developers at UK's Largest Innovation Event", about 2015. https://freepress.quora.com/London-Based-Startup-Takes-Invisible-Armour-Technology-to-Property-Developers-at-UKs-Largest-Innovation-Event
7. EuroInvent 2016 catalogue, Iași, 21 May 2016: "CRYSTALLUM RETICULATUM (CR)". http://www.euroinvent.org/cat/e2016.pdf
8. OSIM trademark register: HOMEPOD, no. 155531 (classes 37 and 42). https://api.osim.ro:8443/tm-registry/detail/trademark.htm?idappli=Y14476
9. Andrei Toma presents Homepod. Video, in Romanian. https://www.youtube.com/watch?v=ZUwPGWM_SR0

<div align="center">

**PAMTAGAM™** · Designed by Andrei Toma · Bucharest · Free for home and educational use

</div>
