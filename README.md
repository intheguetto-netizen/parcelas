# Parcelas · Array Acres

Un juego de granja en 3D para practicar **arrays de multiplicación** (filas × columnas). En la tierra hay carteles con números. Tienes que repartir toda la tierra en parcelas rectangulares, cada una con un solo cartel, y el número del cartel es el área de su parcela. Cuando aciertas, los cultivos crecen fila por fila.

*A 3D farm puzzle game to practice multiplication arrays (rows × columns). Signs on the soil show numbers. Split the whole field into rectangular plots, one sign per plot, where each sign's number is the plot's area. Get it right and the crops grow, row by row.*

## Jugar / Play

Abre `index.html` en el navegador, o la versión publicada en GitHub Pages: **https://intheguetto-netizen.github.io/parcelas/**

*Open `index.html` in a browser, or play the published version on GitHub Pages (link above).*

- 75 niveles en 5 mundos (Maceta → Hacienda), de una granja de 4 × 3 a una de 18 × 14, con números hasta el 48.
- Cada granja tiene **una sola solución**, así que se resuelve con lógica, sin adivinar.
- Al tocar un cartel salen sus pares de factores (los que no caben aparecen tachados).
- Estrellas por nivel, granero con todo lo cosechado y un **álbum** con la tabla 12 × 12 de formaciones: 3 × 4 y 4 × 3 cuentan como distintas.
- 11 cultivos, 8 animales que van llegando a la granja, granjeros y tractores con los que se puede interactuar.
- Español e inglés (EE. UU.). Ratón, táctil y teclado (Z deshacer, H pista, Esc menú).

*75 levels in 5 worlds; every farm has exactly one solution; tap a sign to see its factor pairs; stars, a barn and an album of all 12 × 12 arrays; animals, farmers and tractors to poke; Spanish and US English.*

## Para maestros / For teachers

- Funciona en Chromebooks con Chrome. No hace falta instalar nada ni crear cuentas.
- El progreso (estrellas, álbum y granero) se guarda **solo en ese navegador**. Si el alumno cambia de Chromebook, empieza de cero.
- Sin internet funciona todo menos las fuentes, que se sustituyen por las del sistema.
- Si el ordenador no puede mostrar 3D (WebGL desactivado), el juego muestra un aviso con qué hacer.

*Works on Chromebooks in Chrome, with nothing to install and no accounts. Progress stays in that browser only. Works offline except for the web fonts. If the device can't show 3D, the game explains what to do.*

## Privacidad / Privacy

El juego no envía datos a ningún servidor. La única petición externa son las fuentes de Google Fonts.

*The game sends no data anywhere. The only external request is for the Google Fonts.*

## Desarrollo / Development

```bash
pip install playwright
CHROME=/usr/bin/google-chrome python3 tests/smoke.py
```

Todo el juego está en `index.html`. Los detalles técnicos están en [`CLAUDE.md`](CLAUDE.md). `vendor/three.min.js` es [three.js](https://threejs.org) r128 (licencia MIT). En `extras/` está el primer prototipo, Arraybán.

## Mejoras / Roadmap

El plan de mejoras para CUE SF está en [`MEJORAS.md`](MEJORAS.md). / *The improvement plan for CUE SF is in `MEJORAS.md` (Spanish).*

## Licencia / License

[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/): puedes compartirlo y adaptarlo citando al autor, sin fines comerciales. three.js (`vendor/`) sigue con su licencia MIT. Ver [`LICENSE`](LICENSE).

*You may share and adapt it with credit, for non-commercial purposes. three.js keeps its MIT license.*

## Autor / Author

Creado por Xavi, maestro en San Francisco, con la ayuda de Claude. / *Made by Xavi, a teacher in San Francisco, with help from Claude.*
