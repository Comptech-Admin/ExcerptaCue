# ExcerptaCue: extrae subtítulos de videos a texto

[English](README.md) | **Español**

Muchos videos tienen subtítulos guardados dentro del archivo. ExcerptaCue es una aplicación gratuita para Windows 11 que los guarda como texto que puedes leer, buscar, editar o reutilizar.

### [Descargar para Windows 11](https://github.com/Comptech-Admin/ExcerptaCue/releases/latest) · [Visitar el sitio web](https://comptech-admin.github.io/ExcerptaCue/es/)

![La ventana de ExcerptaCue con tres videos, sus pistas de subtítulos y una vista previa del texto](docs/images/window-es.png)

## Primeros pasos

1. Abre la [página de descarga](https://github.com/Comptech-Admin/ExcerptaCue/releases/latest) (en inglés). En **Assets**, elige el archivo que termina en **Setup.exe** y ejecútalo.
2. Abre ExcerptaCue y arrastra un video o una carpeta completa a la ventana.
3. Marca los subtítulos y los formatos que quieras.
4. Pulsa **Exportar**. Los archivos se guardan junto al video.

> **Es posible que Windows avise que protegió tu PC.** Esto ocurre porque la aplicación aún no está firmada. Si la descargaste de esta página, elige **Más información** y luego **Ejecutar de todas formas**.

No necesitas una contraseña de administrador ni ningún otro programa.

## Por qué usarla

- **Tus videos siguen siendo privados.** Todo ocurre en tu computadora. No se sube nada y tus videos nunca se modifican.
- **Mira el texto antes.** Léelo antes de guardarlo o cópialo todo con un clic.
- **Procesa muchos videos a la vez.** Arrastra una carpeta y elige un idioma para todos.
- **Funciona con los videos más comunes,** como MKV, MP4, MOV, WebM, AVI y TS.
- **En español e inglés.** Sigue el idioma de Windows.

## ¿Qué formato elijo?

| Quiero... | Elige |
|---|---|
| Leer el texto o pegarlo en otro lugar | **Texto simple** |
| Ver cuándo se dice cada línea | **Con marcas de tiempo** |
| Usar los subtítulos en un reproductor o editor de video | **SRT** |
| Agregar subtítulos a una página web | **WebVTT** |
| Conservar fuentes, colores y posiciones | **ASS con estilos** |
| Hacer notas con formato | **Markdown** |
| Abrirlo en una hoja de cálculo | **CSV** |
| Usarlo en un programa | **JSON** |

¿No sabes cuál elegir? Empieza con Texto simple. Puedes exportar varios formatos a la vez.

## Preguntas frecuentes

**¿Por qué no encuentra subtítulos en mi video?** Puede que las palabras sean parte de la imagen o que el video no tenga subtítulos dentro. ExcerptaCue solo guarda subtítulos almacenados como texto, no como imágenes, como los de Blu-ray y DVD.

**¿Puede crear subtítulos escuchando el video?** No. Solo guarda los subtítulos que ya existen.

**¿Puede traducir los subtítulos?** No. Los guarda en los idiomas que ya tiene el video.

**¿Cómo la actualizo?** Descarga y ejecuta el instalador más reciente. Tu configuración se conserva.

**¿Cómo la desinstalo?** Abre Configuración de Windows, luego **Aplicaciones** y **Aplicaciones instaladas**, y desinstala ExcerptaCue.

## Ayuda

- [Primeros pasos](docs/help/0.3.0/es/getting-started.md), [formatos](docs/help/0.3.0/es/formats.md) y [solución de problemas](docs/help/0.3.0/es/troubleshooting.md)
- [Uso desde la línea de comandos](docs/help/0.3.0/es/command-line.md)
- [Informar de un problema](https://github.com/Comptech-Admin/ExcerptaCue/issues/new/choose) (en inglés)
- ¿Algo suena raro en español? [Cuéntanoslo](https://github.com/Comptech-Admin/ExcerptaCue/issues/new?template=language.yml)

## Para desarrolladores

Hecha con Python, FastAPI, React y FFmpeg. Estas páginas están en inglés.

- [Compilarla, probarla o agregar un idioma](CONTRIBUTING.md)
- [Cambios de cada versión](CHANGELOG.md)
- [Documentación y decisiones de diseño](docs/README.md)

## Licencia

ExcerptaCue es software libre bajo la [Licencia Pública General de GNU, versión 3](LICENSE) (en inglés). Se ofrece sin garantía. Copyright (C) 2026 Comptech-Admin.

Incluye FFmpeg, bajo la GNU LGPL versión 3, y otros componentes de código abierto. Sus licencias vienen con la aplicación.
