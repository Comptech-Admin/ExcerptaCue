# Línea de comandos

Todo lo que hace la ventana también se puede hacer escribiendo comandos, lo cual es práctico para los scripts. Abre una terminal en la carpeta donde está instalado ExcerptaCue, que normalmente es:

```powershell
cd "$env:LOCALAPPDATA\Programs\ExcerptaCue"
```

## Ver las pistas de un video

```powershell
.\excerptacue-cli list "D:\Videos\talk.mkv"
```

Cada línea muestra el número de pista, el idioma, la clase y el tipo:

```
1: eng | text | subrip | default
2: spa | text | ass
```

## Guardar los subtítulos

```powershell
.\excerptacue-cli export "D:\Videos\talk.mkv" --format txt,srt
```

Esto guarda todas las pistas de texto en la misma carpeta que el video, por ejemplo `talk.eng.txt`.

| Opción | Qué hace |
|---|---|
| `-f`, `--format` | Uno o más [formatos](formats.md), separados por comas. Predeterminado: `srt` |
| `-l`, `--lang` | Solo este idioma, por ejemplo `eng`. Repítela para agregar más |
| `-t`, `--track` | Solo este número de pista. Repítela para agregar más |
| `-o`, `--out` | Guardar en esta carpeta |
| `-r`, `--recursive` | Incluir subcarpetas |
| `--overwrite` | Reemplazar los archivos existentes |

## Procesar una carpeta completa

```powershell
.\excerptacue-cli export "D:\Videos" --format md --lang eng --out "D:\Transcripts"
```

Si un video falla, los demás continúan.

## Nombres de los archivos

- Los nombres siguen el orden `video.idioma.formato`. Si falta el idioma, aparece `und` (sin determinar).
- Si dos pistas comparten idioma, se agrega el número de pista: `talk.eng.track2.srt`.
- Los archivos existentes se conservan. El nuevo se numera: `talk.eng (2).srt`.

La línea de comandos solo está en inglés.
