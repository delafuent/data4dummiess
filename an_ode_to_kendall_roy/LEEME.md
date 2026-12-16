# una oda a kendall roy

¿De quién habla Reddit después de cada episodio de *Succession*, y con qué palabras? Una serie de posts de Instagram de **data4dummiess**.

**Datos**
- 550.700 comentarios de r/SuccessionTV, escritos en las 48 horas siguientes a cada uno de los 39 episodios. Salen del archivo de Reddit de Arctic Shift.
- 288 artículos de The Guardian sobre la serie, sacados de su API pública.
- Fechas de estreno de Wikipedia.

**Método**
1. Buscamos los personajes que nombra cada comentario, por nombre o apodo.
2. Partimos los comentarios en frases y nos quedamos con las que nombran a un solo personaje: 264.826 frases.
3. VADER puntúa cada frase como positiva, negativa o neutra. El tono neto es el % de frases positivas menos el % de negativas.
4. Comparamos las palabras que rodean a Kendall con las de los demás personajes (log-odds).
5. Hicimos lo mismo con The Guardian y con los comentarios que mencionan a Jeremy Strong.

**Resultados**
- Kendall es el personaje más comentado: aparece en el 14,3 % de los comentarios.
- Sus picos coinciden con sus grandes momentos.
- Las palabras que lo rodean hablan del accidente, las drogas y su gente. Por eso su tono neto es bajo: +2,6 en Reddit y +1,9 en The Guardian.
- Los comentarios sobre Jeremy Strong son positivos, pero cada temporada un poco menos.

**Ojo**
- El tono mide las palabras, no el cariño, y el sarcasmo lo engaña.

Los comentarios y textos originales no se incluyen en el repo.
