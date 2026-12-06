# Pool Cuyano

Juego de pool con mesas de formas raras y tiros contados, en un recorrido por Mendoza:
el bar de la esquina, la bodega, el dique Potrerillos, el viento Zonda, el Aconcagua y la Vendimia.
30 mesas (5 por lugar, la última contra el rival de cada lugar), modo historia con desbloqueo y modo mesa libre.

Jugar: https://robertozapata-has.github.io/pool/

## Acceso
Como Proa del Plata, el juego está en modo invitación: sin el código de capitán se ve el cartel "Próximamente en Play Store".
El capitán entra con `?capitan=CÓDIGO` o tocando 5 veces el logo (es el mismo código que Proa del Plata).

## Jugar con un amigo
El capitán elige una mesa y le manda el link por WhatsApp (conexión directa con PeerJS, sin servidor propio).
Tiran uno y uno, por turnos: cada bola embocada suma un punto; si se te va la blanca, restás un punto.
Al terminar, el anfitrión decide si da la revancha. Si no la da (o el invitado se va), se le cierra la mesa al invitado: no puede reabrirla ni crear partidas y ve el cartel de Play Store.

## Dificultad
Fácil (+5 tiros), Normal (+2) y Difícil (los tiros justos calibrados con el bot). Se elige en la pantalla de cada lugar o en Mesa libre.

## Instalar
Botón «Instalar en el cel» en el inicio (PWA con `manifest.webmanifest` y `sw.js`; funciona sin señal salvo el modo con un amigo).

## Cómo se juega
- Tocá la mesa para apuntar; arrastrá el dedo para afinar y usá las flechas para ajustes mínimos.
- Deslizá la barra de abajo para cargar fuerza y soltá para tirar.
- Tenés 3 blancas por mesa: cada vez que se te va la blanca perdés una, y si se te van las 3 volvés a empezar la mesa. Según los tiros que te sobren, ganás de 1 a 3 estrellas.

## Carpetas
- `index.html`: el juego completo (HTML + JS, sin dependencias).
- `mesa_*.jpg` y `lugar_*.jpg`: mesas y lugares renderizados en Blender.
- `cara_*_habla|gana|pierde.jpg`: caras de los rivales (hechas con Gemini).
- `herramientas/`
  - `gen2.py` y `gen3.py`: definen las mesas (forma, troneras, obstáculos, zonas, viento) y generan `game.json` / `game_blender.json`.
  - `render_blender.py`: arma cada mesa y su entorno en Blender y renderiza la vista cenital (`render_table2`) y la escena del lugar (`render_scene2`).
  - `solver.py`: bot que juega cada mesa para calibrar el límite de tiros (`shots.json`).
