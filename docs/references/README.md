# Manual excerpts (reference)

Scans from the Brazilian instruction manual (Gradiente release), made by a
maintainer from the owned physical copy. Only the two pages that describe
the career mode are included, not the whole manual.

| File | Printed pages | Relevant content |
|------|---------------|------------------|
| `iss2000-brazilian-manual-p15.jpg` | 15 | "Modos de Jogo": **Career (Carreira)** description, with a screenshot of the mode (HP, Coração, Espírito, calendar; training, rest, talk, condition, atmosphere, rating, options) |
| `iss2000-brazilian-manual-p16.jpg` | 16 | **Modo Carreira** (rookie, 3-year span, aim for the International Cup team, up to 110 registered players), **Partidas de Carreira** (Play a match / View Results), saving and quitting |

Each page was cut from the scanned two-page spread and turned upright
with `jpegtran` (lossless: no JPEG recompression):
`jpegtran -rotate 90`, then `-crop 1312x2080+1248+0` (p. 15, right half)
or `-crop 1344x2080+0+0` (p. 16, left half).

Manual text and artwork © Konami / Gradiente.

These files are reproduced for identification, research and commentary
only. The project maintainers own the original Brazilian retail copy
(cartridge, box and manual) shown here. They are **not** covered by this
repository's MIT license, and all rights remain with their holders.
Rights holders may request removal by opening an issue.
