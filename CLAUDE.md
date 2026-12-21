# Parcelas / Array Acres — contexto para Claude

Juego de matemáticas para practicar arrays de multiplicación (filas × columnas). Es una sola página HTML autónoma, sin servidor, en español y en inglés americano. Lo crea Xavi, maestro en San Francisco; habla con él en **español**.

## Cómo se trabaja

- Todo el juego está en `index.html` (lo sirve **GitHub Pages** desde `main`, carpeta raíz). No hay build: se edita directamente.
- `vendor/three.min.js` es three.js r128 (licencia MIT en `vendor/three-LICENSE.txt`). Se carga primero la copia local y, si falta (por ejemplo, al publicar solo `index.html` como artifact de claude.ai), la de cdnjs.
- Después de cada cambio: `CHROME=/usr/bin/google-chrome python3 tests/smoke.py` (necesita `pip install playwright`). Con `SHOTS=/carpeta` guarda capturas. No necesita internet.
- Licencia del juego: **CC BY-NC 4.0** (`LICENSE`); three.js sigue con MIT. El plan de mejoras está en `MEJORAS.md`.
- `extras/arraban-sokoban.html` es el primer prototipo (Sokoban de cubos); no forma parte del juego.

## Idea del juego

El jugador ve una granja en 3D con carteles numerados sobre la tierra. Debe dividir toda la tierra en parcelas rectangulares. Cada parcela contiene un solo cartel, y el número del cartel es el área: filas × columnas. Es un puzle de tipo Shikaku. Cada granja tiene una única solución, así que se resuelve por lógica y sin adivinar.

Cómo se juega:

- Arrastrar sobre la tierra marca un rectángulo. Mientras se arrastra aparece una etiqueta ("2 filas × 4 = 8 ✓" o "2 × 4 = 8, faltan 2").
- Si el rectángulo es correcto, las plantas crecen en filas y columnas, con vallas del color del cultivo.
- Tocar una parcela la quita. Tocar un cartel muestra sus pares de factores en el panel lateral (los que no caben se tachan).
- Se gana al cubrir todas las casillas con parcelas correctas.

## Tecnología

- HTML, CSS y JavaScript en un único archivo, sin build.
- three.js r128 (`vendor/`, con cdnjs de reserva). Cámara ortográfica, sombras suaves y materiales planos (`MeshLambertMaterial`). Todo el aspecto low-poly sale de cajas (`BoxGeometry`) con geometrías y materiales cacheados.
- Fuentes de Google Fonts: Lilita One (títulos) y Nunito (texto).
- Sonido con Web Audio (osciladores, sin archivos de audio).
- Estado guardado en `localStorage` con prefijo `acres-`: `lang`, `sound`, `stars2`, `barn`, `album`, `worldDone`, `menuD`.
- Si no hay three.js o el navegador no tiene WebGL, un bloque al principio del script muestra un aviso bilingüe y detiene el resto.
- Sin internet funciona todo salvo las fuentes de Google (usa las de reserva del sistema).
- El menú tiene un pie (`foot`) que dice que el progreso se guarda en el navegador y enlaza al repositorio. El título de la pestaña cambia con el idioma.
- Teclado: Z deshacer, H pista y Esc menú solo funcionan cuando no hay una ventana abierta; Esc cierra el álbum o el trofeo.

## Generador de puzles (motor)

Cuatro funciones al principio del script:

1. `rng(seed)` es un generador pseudoaleatorio con semilla, para que cada nivel sea reproducible.
2. `generate(W,H,maxArea,seed)` reparte el tablero en rectángulos al azar (ancho y alto ≤ 12, área entre 2 y `maxArea`, con preferencia por rectángulos "gordos" frente a tiras). Después coloca un cartel en una casilla aleatoria de cada rectángulo.
3. `candidates()` y `countSolutions(…, limit=2)` buscan todas las formas de colocar cada cartel y cuentan las soluciones por búsqueda exhaustiva. Solo se acepta el puzle si tiene exactamente una solución.
4. `generate` devuelve `{clues, rects}`. `rects` es la solución, que se usa para el botón de pista.

## Niveles

- `DIFFS` tiene 5 mundos × 15 niveles (75 en total): Maceta, Semillero, Huerto, Granja y Hacienda.
- Cada nivel es `[ancho, alto, áreaMáxima, semilla]`. Los tableros van de 4×3 hasta 18×14, con números de hasta 48 en los carteles.
- Las semillas no son arbitrarias. Un script de planificación (fuera del juego) probó cientos de semillas por nivel y eligió las que producen más formaciones nuevas, para que el álbum se llene. La campaña cubre 91 de las 93 formaciones posibles. Faltan 4×12 y 12×4.
- El botón "Otro huerto" crea una granja nueva del mismo tamaño con semilla aleatoria. Esas variantes no dan estrellas.

## Estrellas, granero y álbum

- **Estrellas:** se empieza con 3. Usar pistas resta (1 pista: −1, más de 2: otra más) y muchos fallos también (más de max(3, parcelas/3)). Mínimo 1 estrella.
- **Granero:** cada cuadro cosechado suma al total del granero, que se guarda entre partidas.
- **Álbum:** es la tabla 12 × 12 (93 casillas válidas). Una casilla se desbloquea al construir esa formación. 3×4 y 4×3 son casillas distintas. Al tocar una conseguida se dibuja la formación. Al tocar una pendiente indica qué cartel buscar.
- **Mundo completado:** al conseguir estrellas en los 15 niveles de un mundo sale un trofeo con felicitación y confeti, con otro mensaje al terminar los 75.

## Escena y animaciones

- **Isla:** margen de 4 casillas alrededor de la parcela, con camino de tierra, granero, árboles, rocas, flores, valla blanca y espuma en el agua.
- **Cultivos:** 11 funciones `CROPS[i]` (zanahoria, tomate, maíz, calabaza, berenjena, fresa, girasol, col, pimiento, sandía y lechuga). Cada una crea piezas con un instante de aparición (`start`). Las piezas crecen una tras otra con un rebote (`easeBack`, 2,4 s en total), y las plantas empiezan fila por fila. El fruto se marca con `fruit` y suena un "pop" al madurar.
- **Animales:** 8 tipos (gallina, pato, conejo, cerdo, gatito, perro, oveja y caballo), cada uno con su modelo, su forma de moverse y su sonido. Los patos nadan alrededor de la isla. Aparecen según el nivel (pasando por el índice global 0 a 74): gallina, pato y conejo desde el principio, cerdo en el nivel 6, gatito en el 15, perro en el 25, oveja en el 35 y caballo en el 47. Al estrenar uno sale el aviso "Nuevo vecino en la granja".
- **Granjeros y granjeras:** se generan al azar con 6 tonos de piel, 7 colores de pelo, 6 peinados, pañuelos, sombreros y gorras, y nombres de orígenes muy variados. El nombre no está ligado al aspecto. Caminan moviendo brazos y piernas, y saludan al tocarlos.
- **Tractores:** 1 por granja (2 en Granja y Hacienda). Recorren el camino de tierra con humo y conductor. Si se tocan, pitan.
- **Interacción:** al tocar animales, granjeros o tractores reaccionan y hacen su sonido o dicen una frase (en el idioma elegido).
- **Cosecha al ganar:** los frutos salen volando hacia el contador del granero (elementos DOM animados), se encienden las estrellas una a una y sale el confeti en 3D.

## Interfaz

- Menú de inicio con idioma, mundos, niveles (con estrellas), álbum y progreso. La granja de fondo gira despacio y muestra a todos los animales.
- Barra superior con el nivel actual ("Semillero · Nivel 7/15"), una fila de casillas de progreso, parcelas colocadas, cronómetro y granero. Al empezar cada nivel aparece un cartel grande con el mundo, el número y el tamaño.
- Pantalla de victoria con cosecha, cuentas ("4 + 8 + 6 = 6 × 6") y formaciones nuevas.
- El diseño se adapta a móvil: la barra superior se reorganiza y el tablero va encima del panel lateral.
- Textos en el objeto `T` (claves `es` y `en`), con la función `t("clave",{datos})`. El cambio de idioma funciona en cualquier momento.

## Limitaciones conocidas

- Probado en Chrome sin pantalla (SwiftShader) y en tamaño de móvil simulado. Falta probarlo en los Chromebooks de clase.
- Los tableros grandes de Hacienda tienen miles de piezas, así que un dispositivo antiguo puede ir lento.
- El progreso es por navegador y por dispositivo. Al cambiar de cuenta, de navegador o de dispositivo se empieza de cero.
- Cambiar la lista de niveles `DIFFS` o el tamaño del margen altera las partidas guardadas. Conviene cambiar la clave `stars2` si se rehacen los niveles.

## Ideas para seguir

- Modo de práctica con una tabla concreta (solo carteles que sean múltiplos de 6, por ejemplo).
- Modo "construye": dado un número, el alumno elige cuántas formaciones distintas hay antes de colocarlas.
- Retos de división (reparte 12 en 3 filas) y de propiedad distributiva (un array partido en dos).
- Informe para el profesor con las estrellas y las formaciones del álbum de cada alumno. Para eso haría falta guardar los datos fuera del navegador.
