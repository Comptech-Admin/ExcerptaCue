# ExcerptaCue: extrae subtítulos de videos a texto

[English](README.md) | **Español**

ExcerptaCue es una aplicación gratuita para Windows 11 que extrae los subtítulos guardados dentro de videos MKV, MP4 y otros, y los guarda como SRT, texto simple y más formatos. Arrastra un video o una carpeta completa.

**[Descargar para Windows 11](https://github.com/Comptech-Admin/ExcerptaCue/releases/latest)** · [Sitio web](https://comptech-admin.github.io/ExcerptaCue/es/)

![La ventana de ExcerptaCue con tres videos, sus pistas de subtítulos y una vista previa del texto](docs/images/window-es.png)

## Qué hace

- **Extrae subtítulos incrustados** de MKV, MP4, MOV, WebM, AVI, TS y más.
- **Procesa muchos videos a la vez.** Arrastra una carpeta y elige un idioma para todos.
- **Muestra el texto antes de guardarlo**, o copia la transcripción completa para pegarla en un chat de IA.
- **Funciona en tu computadora.** Tus videos no se suben a ningún sitio y nunca se modifican.
- **No necesita nada más.** FFmpeg está incluido.
- **Está en español e inglés**, y sigue el idioma de Windows.

## Formatos de salida

| Formato | Ideal para |
|---|---|
| SRT, WebVTT, ASS | Reproductores, editores y video en la web |
| Texto simple, texto con marcas de tiempo, Markdown | Lectura, notas y chats de IA |
| CSV, JSON | Hojas de cálculo y scripts |

## Cómo extraer los subtítulos de un video

1. [Descarga el instalador](https://github.com/Comptech-Admin/ExcerptaCue/releases/latest) y ejecútalo. No se necesita contraseña de administrador.
2. Arrastra un video o una carpeta a la ventana.
3. Marca las pistas de subtítulos y los formatos que quieras.
4. Pulsa **Exportar**.

Es posible que Windows muestre un aviso de que protegió tu PC, porque la aplicación aún no está firmada. Elige **Más información** y luego **Ejecutar de todas formas**.

Más ayuda: [primeros pasos](docs/help/0.3.0/es/getting-started.md), [formatos](docs/help/0.3.0/es/formats.md), [línea de comandos](docs/help/0.3.0/es/command-line.md), [solución de problemas](docs/help/0.3.0/es/troubleshooting.md).

## Preguntas frecuentes

**¿Puede leer subtítulos que son parte de la imagen?** No. Solo lee pistas de subtítulos de texto. No admite subtítulos grabados en la imagen, ni los de Blu-ray (PGS) o DVD (VobSub), que son imágenes.

**¿Puede crear subtítulos para un video que no los tiene?** No. Extrae los subtítulos que ya están dentro del archivo.

**¿Traduce los subtítulos?** No. Los guarda en los idiomas que contiene el video.

## Ayuda a mejorar la traducción

¿Ves algo que suena raro en español? [Cuéntanoslo](https://github.com/Comptech-Admin/ExcerptaCue/issues/new?template=language.yml).

## Licencia

Copyright (C) 2026 Comptech-Admin. ExcerptaCue es software libre bajo la [Licencia Pública General de GNU, versión 3](LICENSE) (texto en inglés). Se ofrece sin garantía.

Incluye FFmpeg bajo la GNU LGPL versión 3 y otros componentes de código abierto cuyas licencias se incluyen con la aplicación.
