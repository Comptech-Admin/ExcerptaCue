# Formatos de salida

| Formato | Nombre en comandos | Archivo | Ideal para |
|---|---|---|---|
| SRT | `srt` | `.srt` | Reproductores y editores de video |
| WebVTT | `vtt` | `.vtt` | Video en la web |
| ASS con estilos | `ass` | `.ass` | Conservar fuentes, colores y posiciones |
| Texto simple | `txt` | `.txt` | Texto limpio para pegar en un chat de IA |
| Con marcas de tiempo | `timed` | `.timed.txt` | Texto con la hora de inicio de cada línea |
| Markdown | `md` | `.md` | Una transcripción fácil de leer, con tiempos |
| CSV | `csv` | `.csv` | Excel y otras hojas de cálculo |
| JSON | `json` | `.json` | Scripts y otros programas |

**Cómo se limpia el texto**
- Todos los formatos de texto y de datos quitan los estilos, como la cursiva y los colores.
- Texto simple, Con marcas de tiempo y Markdown también unen las repeticiones seguidas de una misma línea. Si una línea de verdad se dice dos veces, se conserva.
- SRT conserva la negrita y la cursiva. Al convertir desde otro tipo, quita las fuentes y los colores, porque muchos reproductores muestran esos códigos como texto. Usa ASS con estilos para conservarlos.
- En CSV, a las líneas que empiezan con `=`, `+`, `-` o `@` se les agrega un apóstrofo al principio, para que la hoja de cálculo las muestre como texto y nunca las ejecute como fórmula.
- Las figuras dibujadas en los subtítulos con estilos se omiten en todos los formatos, excepto en ASS con estilos.
