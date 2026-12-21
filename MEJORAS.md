# Parcelas · Mejoras propuestas

Plan de mejoras para presentar **Parcelas / Array Acres** en el festival de CUE SF (abril de 2027) y para dejar el juego más pulido. Para cada mejora explico qué es, por qué merece la pena, cómo la haría en el código y cuánto trabajo lleva.

Estado de partida (diciembre de 2026): el juego está publicado en GitHub Pages, funciona en Chrome de ordenador y de móvil, y el nivel 1 se puede jugar y ganar sin errores. Falta probarlo en los Chromebooks de clase.

**Esfuerzo:** 🟢 una tarde · 🟡 un par de sesiones · 🔴 un proyecto de varios días.

## Estado (20 de diciembre de 2026): ✅ todas aplicadas

| # | Mejora | Estado |
|---|---|---|
| 1 | Marcar parcelas sin arrastrar | ✅ Toca y toca, teclado completo y, además, pellizco para hacer zoom |
| 2 | Clases y maestros | ✅ Igual que ¡Que Quepa!, con «números difíciles» por alumno |
| 3 | Hoja para maestros | ✅ `docs/maestros.html` y `docs/maestros.pdf` (español e inglés), enlazada desde el menú |
| 4 | Gráficos ligeros | ✅ Automático, con botón en el menú; en la granja más grande, de 1456 a 438 llamadas de dibujo |
| 5 | Modo feria | ✅ `?feria` en la dirección |
| 6 | Página con todos los juegos | ✅ En `hub/`; ya se ve en /parcelas/hub/. Falta crear el repositorio `intheguetto-netizen.github.io` para la dirección corta |
| 7 | Tutorial animado | ✅ |
| 8 | Música de fondo | ✅ |
| 9 | Álbum completo | ✅ La campaña cubre las 93 formaciones |
| 10 | Errores que enseñan | ✅ |
| 11 | Zoom y vuelta | ✅ La vuelta es de 180° (ver abajo) |
| 12 | Licencia | ✅ CC BY-NC 4.0 |

Todo está cubierto por `tests/features.py`. Falta probarlo en los Chromebooks de clase.

---

## Parte 1 · Para la presentación en CUE SF

### 1. Marcar parcelas sin arrastrar 🟡 ✅

**Qué es.** Ahora la única forma de hacer una parcela es arrastrar el ratón de una esquina a la otra. Propongo dos formas más:

- **Toca y toca:** tocas una casilla (se queda marcada y parpadea) y luego tocas la esquina opuesta. Mientras mueves el puntero entre los dos toques, se ve la parcela fantasma con su etiqueta, igual que al arrastrar.
- **Con el teclado:** un cursor sobre la tierra que se mueve con las flechas. Espacio o Intro fija la primera esquina, las flechas estiran el rectángulo y otro Espacio lo coloca. Supr quita la parcela que hay debajo del cursor y Tab salta de cartel en cartel.

**Por qué.** Con Samurai Pizza ya vimos que a muchos alumnos les cuesta mantener pulsado el trackpad del Chromebook mientras mueven el dedo. Arrastrar sobre un tablero de 18 × 14 es todavía más difícil. Con el teclado, además, el juego es **accesible** para quien no puede usar el ratón, y eso es algo que en CUE se valora mucho.

**Cómo lo haría.** Todo está en la parte de «entrada» del script (`pointerdown`, `pointermove` y `pointerup`). Ahora un toque sin mover ya tiene su función: selecciona un cartel o quita una parcela. Por eso el «toca y toca» empezaría solo al tocar tierra libre. Para el cursor de teclado haría falta una caja fina en 3D y reutilizar `showGhost()`. La etiqueta que se ve al arrastrar («2 filas × 4 = 8 ✓») tiene que salir igual con las tres formas.

**Cuidado con.** El toque en un cartel tiene que seguir mostrando sus factores. Hay que probarlo en un Chromebook real con el trackpad y con la pantalla táctil, si la tiene.

---

### 2. Clases y maestros, como en los otros juegos 🔴 ✅

**Qué es.** El mismo sistema que ya tienen Samurai Pizza, ¡Que Quepa! y Multiplication Dash:

- El alumno entra con sus **3 letras** y el **código de clase** de 4 letras.
- Cada maestro crea su cuenta y sus clases en ese ordenador, con la contraseña cifrada.
- Desde «Mi clase», el alumno pulsa **Entregar mi progreso** y descarga un archivo que sube a Google Classroom.
- El maestro carga muchos archivos a la vez y ve, para cada alumno, las estrellas por nivel, el álbum, las pistas usadas y los fallos. También puede descargar un CSV.
- Tu **cuenta de administrador**, con la misma contraseña que en los otros juegos, ve todas las clases.

**Por qué.** Ahora el progreso vive solo en el navegador y el maestro no ve nada. Para el evaluador de CUE, la pregunta clave es «¿cómo sabe el maestro qué ha aprendido cada alumno?». Además, si los cinco juegos funcionan igual, se presentan como una colección coherente y no como cinco juegos sueltos.

**Cómo lo haría.** Copiaría el módulo de clases de ¡Que Quepa! (`09b_classes.js`), que ya está probado y no necesita servidor, y lo adaptaría:

- El estado pasa de las claves sueltas `acres-*` a un registro por jugador `{stars, album, barn, worldDone, hints, errors, secs}`. La primera vez se migra lo que ya hubiera en el navegador.
- Se guarda un dato pedagógico nuevo: **en qué números falla cada alumno**. Por ejemplo, si con el 24 marca siempre 3 × 6, el panel lo diría.
- La pantalla de entrada iría antes del menú, con un botón para «jugar sin nombre».

**Cuidado con.** Es el cambio más grande de la lista. Antes de tocar nada conviene acordar qué datos quieres ver en el panel.

---

### 3. Hoja para maestros con los estándares Common Core 🟢 ✅

**Qué es.** Una página en español y en inglés (`docs/maestros.md` y un PDF para imprimir) con qué trabaja el juego, cómo usarlo en 20 minutos de clase y preguntas para comentar después.

**Estándares que trabaja** (comprobados en las fuentes oficiales):

| Estándar | Qué dice | Dónde aparece en el juego |
|---|---|---|
| **3.OA.A.1** | Interpretar un producto como el total de objetos en grupos iguales (5 × 7 = 5 grupos de 7). | Cada parcela son filas iguales de plantas. Al ganar sale la suma: «4 + 4 + 4 = 3 × 4». |
| **3.OA.B.5** | Aplicar las propiedades de las operaciones, como la conmutativa. | En el álbum, 3 × 4 y 4 × 3 son casillas distintas con el mismo número. |
| **3.MD.C.7** | Relacionar el área con la multiplicación y la suma, y encontrar el área de un rectángulo embaldosándolo. | Cada cartel es el área de su parcela, y la granja entera es la suma de todas. |
| **4.OA.B.4** | Encontrar todos los pares de factores de un número entre 1 y 100 y decidir si es primo o compuesto. | El panel de pistas enseña los pares de factores de cada cartel y avisa cuando el número es primo. |

**Por qué.** En las propuestas para CUE, una tabla así es lo primero que miran los evaluadores y los coordinadores del distrito.

**Cómo lo haría.** Solo es texto. Puedo enlazarla desde el pie del menú, junto a «Código del juego».

---

### 4. Gráficos ligeros automáticos 🟡 ✅

**Qué es.** Si el juego detecta que va lento, baja la calidad por sí solo, y también se puede bajar a mano con un botón.

**Por qué.** El resumen técnico avisa de que los tableros grandes de Hacienda (hasta 18 × 14) tienen **miles de piezas en 3D** con sombras suaves. Un Chromebook de clase puede ir a tirones, y en una demo en directo eso se nota mucho.

**Cómo lo haría.**

- Medir los fotogramas por segundo durante los primeros segundos de cada nivel. Si bajan de unos 30, pasar a modo ligero.
- En modo ligero: sin sombras (`renderer.shadowMap.enabled=false`), sombras más pequeñas, menos decoración (flores, rocas, espuma), menos humo de tractor y `pixelRatio` 1.
- Una mejora de fondo para todos los equipos: unir las piezas que no se mueven (la valla, la tierra y los árboles) en una sola geometría por material. Así hay muchas menos llamadas de dibujo.
- Guardar la elección en `acres-gfx`.

**Cuidado con.** Lo ideal es medirlo en el modelo exacto de Chromebook de tu centro.

---

### 5. Modo feria para la mesa del festival 🟢 ✅

**Qué es.** Un modo para el puesto de CUE:

- **Reto de 2 minutos:** tres granjas pequeñas seguidas contra el reloj, con un marcador del día en esa pantalla.
- **Reinicio entre visitantes:** un botón, o 60 segundos sin tocar nada, vuelve a la granja girando del menú y borra el progreso de la sesión.
- **Código QR** en el menú y en la hoja para maestros, para que los visitantes se lleven el juego en el móvil.
- Se activa con `?feria` en la dirección, así que en clase no se ve.

**Por qué.** En una feria la gente se para uno o dos minutos. Los 75 niveles no caben en ese tiempo, pero un reto corto sí, y el QR hace que el juego se vaya con ellos.

**Cómo lo haría.** Las granjas del reto salen de semillas fijas de `generate()`. Como el juego sigue funcionando sin internet una vez cargado, el QR puede ser una imagen SVG dentro del propio archivo.

---

### 6. Una página con todos tus juegos 🟢 ✅

**Qué es.** Una página de inicio con los cinco juegos (Samurai Pizza, Pollo Delivery, Multiplication Dash, ¡Que Quepa! y Parcelas). Cada uno tendría una captura, la materia que trabaja, el curso y un botón de «Jugar».

**Por qué.** En CUE das **una sola dirección** y un solo QR en lugar de cinco. Además, deja claro que es una colección de un mismo maestro, pensada para Chromebooks.

**Cómo quedó:** la página está en `hub/index.html` y ya funciona en https://intheguetto-netizen.github.io/parcelas/hub/. Los pasos para moverla a la dirección corta están en `hub/LEEME.md`.

**Cómo lo haría.** Un repositorio nuevo llamado `intheguetto-netizen.github.io`, que GitHub publica en `https://intheguetto-netizen.github.io/`. Lo tienes que crear tú en GitHub, porque desde aquí no puedo crear repositorios. Pollo Delivery solo aparecería cuando tengas el permiso de la familia de Lorenzo.

---

## Parte 2 · Para dejar el juego más pulido

### 7. Tutorial animado en el primer nivel 🟡 ✅

**Qué es.** En el nivel 1, una mano animada arrastra la primera parcela por el niño (o hace toque y toque, si la mejora 1 ya está hecha) mientras la etiqueta va diciendo «1 fila × 2… 2 filas × 2 = 4 ✓». Después la mano señala otro cartel y espera. No hace falta leer.

**Por qué.** Ahora las instrucciones son texto en el menú. Los más pequeños, y los alumnos que aún no leen bien en español o en inglés, aprenden antes viendo.

**Cómo lo haría.** Una mano en SVG encima del lienzo, movida con la proyección de las casillas a pantalla (la misma cuenta que ya usa la etiqueta fantasma). Solo saldría la primera vez, con `acres-tuto`, y en el menú habría un botón «Ver cómo se juega».

---

### 8. Música de fondo suave 🟢 ✅

**Qué es.** Una melodía tranquila de granja (ukelele, xilófono y percusión suave), hecha con código como los sonidos que ya tiene. Cada mundo tendría su variación, y habría un botón aparte para apagarla sin quitar los efectos.

**Por qué.** Tus otros juegos tienen música, y la música hace que el juego se sienta terminado. En un aula tiene que poder apagarse con un solo toque.

**Cómo lo haría.** Igual que las pistas que ya hicimos para ¡Que Quepa! y Multiplication Dash, con osciladores de Web Audio y un secuenciador pequeño, así que no hace falta ningún archivo de audio. El volumen bajaría un poco durante la cosecha para que se oigan los «pop».

---

### 9. Completar el álbum (4 × 12 y 12 × 4) 🟢 ✅

**Qué es.** Según el resumen técnico, el álbum tiene 93 casillas, pero la campaña solo consigue 91. Ningún nivel pide **4 × 12** ni **12 × 4**, así que un alumno que lo juegue todo nunca puede completar el álbum.

**Por qué.** Para un niño, un álbum imposible de completar es una trampa. Llegar al 93/93 es el gran premio del juego.

**Cómo lo haría.** Buscar semillas para uno o dos niveles de Hacienda que generen un 48 en forma de 4 × 12 y otro en 12 × 4. Se puede comprobar en el ordenador recorriendo los 75 niveles con `generate()`. Si cambio niveles ya existentes, las estrellas guardadas de esos niveles dejarían de corresponder, así que lo mejor es tocar los últimos niveles o añadir un nivel bonus.

---

### 10. Errores que enseñan 🟡 ✅

**Qué es.** Ahora, cuando una parcela no cuadra, sale un aviso de texto («2 × 4 = 8, faltan 2») y la parcela se pone roja. Propongo que el error se vea en el propio tablero:

- **Faltan casillas:** las plantas de la parcela crecen y se ven huecos punteados donde faltan, por ejemplo «faltan 2».
- **Sobran casillas:** las plantas que sobran se marchitan y se caen.
- **Dos carteles dentro:** los dos carteles saltan y se iluminan.

**Por qué.** El error pasa a ser una pista visual de la multiplicación y no solo una «X roja». Es justo la idea de los arrays: ver qué fila incompleta falta.

**Cómo quedó:** si faltan casillas, brota una plantita por casilla y un letrero dice «6 / 8». Si sobran, las plantas que pasan del número se marchitan, así se cuentan las que sobran. Si hay dos carteles dentro, los carteles saltan, y sin cartel sale un «?».

**Cómo lo haría.** Se apoya en `judge()`, que ya sabe qué ha pasado (`short`, `over`, `many`, `noNum`). Solo falta dibujarlo en `makePlot()` con piezas que se desvanecen al cabo de un par de segundos.

---

### 11. Zoom y giro de la cámara 🟡 ✅

**Qué es.** Rueda del ratón o pellizco para acercar, y dos botones para girar la granja 90°.

**Por qué.** En los tableros grandes las casillas salen pequeñas en una pantalla de Chromebook, y algunos carteles pueden quedar tapados por los árboles o los tractores.

**Cómo lo haría.** La cámara ya es ortográfica y se ajusta en `fit()`. Habría que añadirle un factor de zoom y un ángulo (`yaw`). La entrada por raycasting ya funciona con cualquier ángulo. Los textos «filas» y «columnas» tienen que seguir teniendo sentido al girar.

**Cómo quedó:** el botón da **media vuelta (180°)** en lugar de 90°. Así las filas siguen viéndose como filas y 3 × 4 no se convierte en 4 × 3 a mitad de partida, algo que confundiría el álbum. Con la vuelta se ven los carteles y las parcelas desde el otro lado. El zoom funciona con los botones + y −, la rueda del ratón, el pellizco y las teclas + y −.

---

### 12. Licencia ✅ hecho

El juego tiene ahora licencia **Creative Commons Reconocimiento-NoComercial 4.0 (CC BY-NC 4.0)**. Está en el archivo `LICENSE`. three.js mantiene su propia licencia MIT (`vendor/three-LICENSE.txt`).

---

## Orden recomendado hasta abril

| Cuándo | Qué |
|---|---|
| Vacaciones de invierno | 9 (álbum), 3 (hoja de estándares), 1 (marcar sin arrastrar) |
| Enero | Probar en Chromebooks de clase, 4 (gráficos ligeros), 7 (tutorial) |
| Febrero | 2 (clases y maestros) y recoger datos reales de clase |
| Marzo | 10 (errores), 8 (música), 6 (página de juegos), 5 (modo feria), ensayo de la demo |
