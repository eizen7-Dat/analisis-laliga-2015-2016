# ⚽ Análisis LaLiga 2015/2016: SQL, Excel, Power BI y Python

Proyecto de Data Analytics de punta a punta: a partir de una base de datos real de fútbol europeo, construyo la **tabla de posiciones de LaLiga 2015/2016** y la analizo con cuatro herramientas, cada una cumpliendo un rol distinto dentro del flujo de trabajo.

| Herramienta | Rol en el proyecto |
|---|---|
| **SQL** (SQLite) | Extracción y cálculo de métricas desde la base de datos |
| **Excel** | Limpieza, formato condicional y gráfico |
| **Power BI** | Dashboard interactivo |
| **Python** (pandas, matplotlib, seaborn) | Análisis estadístico y visualizaciones |

---

## 📦 Dataset

**European Soccer Database** (Kaggle): https://www.kaggle.com/datasets/hugomathien/soccer

Base SQLite con más de 25,000 partidos de 11 ligas europeas (temporadas 2008-2016). Tablas principales: `Match`, `Team`, `League`, `Player`, `Country`, `Player_Attributes`, `Team_Attributes`.

> ⚠️ El archivo `database.sqlite` pesa ~298 MB y supera el límite de GitHub (100 MB), por eso **no está incluido en este repositorio**. Para reproducir el proyecto, descárgalo desde Kaggle y colócalo en la misma carpeta que los demás archivos.

---

## 🗂️ Estructura del repositorio

```
├── README.md
├── analisis_laliga.py            # Código Python
├── laliga_2015_2016.xlsx         # Análisis en Excel
├── dashboard_laliga_2015_2016.pbix   # Dashboard Power BI
└── *.png / *.PNG                 # Capturas y gráficos
```

---

## 1️⃣ SQL: Extracción de datos

**Herramienta:** DB Browser for SQLite

### Pasos
1. Descargué la base de datos desde Kaggle y la abrí en **DB Browser for SQLite**.
2. Exploré la estructura con `SELECT name FROM sqlite_master WHERE type = 'table';` y revisé las ligas disponibles con `SELECT * FROM League;`.
3. Elegí la liga **Spain LIGA BBVA** y la temporada **2015/2016**.
4. Construí una consulta que cruza las tablas `Team`, `Match` y `League` (con `JOIN`) para calcular por equipo:
   - Partidos jugados, victorias, empates y derrotas
   - Goles a favor, goles en contra y diferencia de goles
   - Puntos (3 por victoria, 1 por empate)
5. Usé `CASE WHEN` para contemplar si el equipo jugó de local o de visitante, `GROUP BY` para agrupar por equipo y `ORDER BY puntos DESC, diferencia_goles DESC` para ordenar como una tabla real.

### Captura del resultado
![Resultado de la consulta SQL](sql_tabla_posiciones.png)

<details>
<summary><b>Ver consulta SQL completa</b></summary>

```sql
SELECT 
    t.team_long_name AS equipo,
    COUNT(*) AS partidos,
    SUM(CASE WHEN m.home_team_api_id = t.team_api_id AND m.home_team_goal > m.away_team_goal THEN 1
             WHEN m.away_team_api_id = t.team_api_id AND m.away_team_goal > m.home_team_goal THEN 1 ELSE 0 END) AS victorias,
    SUM(CASE WHEN m.home_team_api_id = t.team_api_id AND m.home_team_goal = m.away_team_goal THEN 1
             WHEN m.away_team_api_id = t.team_api_id AND m.away_team_goal = m.home_team_goal THEN 1 ELSE 0 END) AS empates,
    SUM(CASE WHEN m.home_team_api_id = t.team_api_id AND m.home_team_goal < m.away_team_goal THEN 1
             WHEN m.away_team_api_id = t.team_api_id AND m.away_team_goal < m.home_team_goal THEN 1 ELSE 0 END) AS derrotas,
    SUM(CASE WHEN m.home_team_api_id = t.team_api_id THEN m.home_team_goal
             WHEN m.away_team_api_id = t.team_api_id THEN m.away_team_goal ELSE 0 END) AS goles_favor,
    SUM(CASE WHEN m.home_team_api_id = t.team_api_id THEN m.away_team_goal
             WHEN m.away_team_api_id = t.team_api_id THEN m.home_team_goal ELSE 0 END) AS goles_contra,
    SUM(CASE WHEN m.home_team_api_id = t.team_api_id THEN m.home_team_goal
             WHEN m.away_team_api_id = t.team_api_id THEN m.away_team_goal ELSE 0 END) -
    SUM(CASE WHEN m.home_team_api_id = t.team_api_id THEN m.away_team_goal
             WHEN m.away_team_api_id = t.team_api_id THEN m.home_team_goal ELSE 0 END) AS diferencia_goles,
    SUM(CASE WHEN m.home_team_api_id = t.team_api_id AND m.home_team_goal > m.away_team_goal THEN 3
             WHEN m.away_team_api_id = t.team_api_id AND m.away_team_goal > m.home_team_goal THEN 3
             WHEN m.home_team_api_id = t.team_api_id AND m.home_team_goal = m.away_team_goal THEN 1
             WHEN m.away_team_api_id = t.team_api_id AND m.away_team_goal = m.home_team_goal THEN 1 ELSE 0 END) AS puntos
FROM Team t
JOIN Match m ON t.team_api_id = m.home_team_api_id OR t.team_api_id = m.away_team_api_id
JOIN League l ON m.league_id = l.id
WHERE l.name = 'Spain LIGA BBVA'
AND m.season = '2015/2016'
GROUP BY t.team_long_name
ORDER BY puntos DESC, diferencia_goles DESC;
```

</details>

---

## 2️⃣ Excel: Limpieza y visualización

**Archivo:** `laliga_2015_2016.xlsx`

### Pasos
1. Copié los resultados de la consulta SQL y los pegué en una hoja de Excel.
2. Convertí el rango en una **Tabla** (Insertar → Tabla) con encabezados y le apliqué un estilo de diseño.
3. Apliqué **formato condicional con barras de datos** en la columna `puntos` para ver de un vistazo qué equipos lideran.
4. Creé un **gráfico de barras** con equipo vs. puntos y le agregué el título *"LaLiga 2015/2016 - Tabla de Posiciones"*.

### Capturas
**Tabla con formato condicional**

![Tabla en Excel](excel_cuadro.PNG)

**Gráfico de posiciones**

![Gráfico en Excel](excel_graficoPosiciones.PNG)

---

## 3️⃣ Power BI: Dashboard interactivo

**Archivo:** `dashboard_laliga_2015_2016.pbix`

### Pasos
1. En Power BI Desktop usé **Obtener datos → Excel** y cargué `Tabla1` del archivo `laliga_2015_2016.xlsx`.
2. **Página 1:** gráfico de barras agrupadas con `equipo` en el eje Y y `puntos` en el eje X, con diseño y fondo personalizados.
3. **Página 2:** visual de **Tabla** con la clasificación completa (equipo, partidos, victorias, empates, derrotas, goles a favor, goles en contra, diferencia de goles y puntos), con filas con bandas, totales y título.

### Capturas
**Página 1: Puntos por equipo**

![Dashboard Power BI - gráfico de puntos](pb_graficoSumaPuntos.PNG)

**Página 2: Tabla de clasificación**

![Dashboard Power BI - tabla de clasificación](pb_cuadroClasificacion.PNG)

---

## 4️⃣ Python: Análisis estadístico y visualización

**Archivo:** `analisis_laliga.py`  
**Librerías:** `pandas`, `matplotlib`, `seaborn`, `sqlite3`

### Pasos
1. Instalé las librerías: `pip install pandas matplotlib seaborn` (`sqlite3` ya viene incluido en Python).
2. Me conecté a la base de datos con `sqlite3.connect('database.sqlite')`.
3. Ejecuté la consulta SQL desde Python con `pd.read_sql_query()` y obtuve un **DataFrame** de pandas.
4. Generé tres visualizaciones y las guardé como imágenes con `plt.savefig()`.

```python
conn = sqlite3.connect('database.sqlite')
df = pd.read_sql_query(query, conn)
```

### Visualizaciones

**Gráfico de barras: puntos por equipo**

![Gráfico de barras](laliga_puntos%28GarficoBarras%29.png)

**Gráfico de dispersión: goles a favor vs. puntos**

![Gráfico de dispersión](laliga_goles_vs_puntos%28Dispersi%C3%B3n%29.png)

**Heatmap: rendimiento normalizado del Top 10**

![Heatmap](laliga_heatmap.png)

---

## 📊 Resultados destacados

- 🥇 **FC Barcelona** campeón con **91 puntos** y 112 goles a favor.
- 🥈 **Real Madrid** subcampeón con **90 puntos** y 110 goles a favor.
- 🥉 **Atlético de Madrid** completó el podio de la temporada.
- Existe una **relación positiva entre goles a favor y puntos**: los equipos que más goles anotan tienden a sumar más puntos.

---

## 🚀 Cómo reproducir el proyecto

1. Clona este repositorio.
2. Descarga `database.sqlite` desde [Kaggle](https://www.kaggle.com/datasets/hugomathien/soccer) y colócalo en la carpeta del proyecto.
3. Instala las dependencias: `pip install pandas matplotlib seaborn`
4. Ejecuta `python analisis_laliga.py`

---

## 👤 Autor

**Franco Salazar**: Data Analytics  
GitHub: [@franco27-dev](https://github.com/franco27-dev)
