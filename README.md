# Montalia

Sube tus vídeos, elige cómo los quieres y tu ordenador los monta. Tus vídeos no salen de tu ordenador.

También monta podcasts: escucha el audio y, si enciendes «Podcast automático», pone la imagen de cada libro, persona o lugar que se nombra. Para encontrarlas manda esos nombres a Wikipedia, Wikidata, Wikimedia Commons y Open Library; el audio no sale de tu ordenador.

**Hace falta una clave.** Al abrirla sale el código de tu ordenador: envíaselo a quien te ha pasado este enlace y te dará la tuya. Vale para un ordenador.

Necesitas internet para instalarla y unos 9 GB libres. La primera vez descarga unos 4 GB.

## Windows

1. Abre el menú Inicio, escribe **PowerShell** y ábrelo.
2. Copia esta línea, pégala y pulsa Intro:

```powershell
irm https://github.com/EricZanni/montalia/releases/latest/download/windows.ps1 | iex
```

## Mac

Para macOS 13 o más nuevo, con chip de Apple (M1 o posterior) o con Intel. En los Intel, Estudio va bastante más lento.

1. Pulsa Cmd + Espacio, escribe **Terminal** y ábrelo.
2. Copia esta línea, pégala y pulsa Intro:

```bash
curl -fsSL https://github.com/EricZanni/montalia/releases/latest/download/mac.sh | bash
```

Al acabar tendrás el icono de Montalia en el escritorio. Se actualiza sola al abrirla.

## Qué hace esa línea

Descarga la app a la carpeta «Montalia» de tu usuario, comprueba que ha llegado entera y la instala. No pide tu contraseña ni cambia la seguridad del ordenador. Puedes leer antes lo que hace: [Windows](https://github.com/EricZanni/montalia/releases/latest/download/windows.ps1) y [Mac](https://github.com/EricZanni/montalia/releases/latest/download/mac.sh). Pega solo líneas de páginas en las que confíes.

En Windows también puedes bajar [el .zip](https://github.com/EricZanni/montalia/releases/latest/download/Montalia.zip), descomprimirlo y abrir «Instalar Montalia». Por ese camino puede salir un aviso de Windows, porque la app no lleva firma de pago.

## Quitarla

Borra las carpetas «Montalia» y «.montador-app» de tu usuario y el icono. En «.montador-app» están también tus proyectos: guarda antes tus vídeos.

Autores y licencias: archivo LICENCIAS.md, dentro de la app.
