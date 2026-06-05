import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import sqlite3
#conexion base de datos
conn=sqlite3.connect('database.sqlite')

#extraccion de datos La liga 2015-2016
query = """
SELECT 
    t.team_long_name AS equipo,
    SUM(CASE WHEN m.home_team_api_id = t.team_api_id AND m.home_team_goal > m.away_team_goal THEN 3
             WHEN m.away_team_api_id = t.team_api_id AND m.away_team_goal > m.home_team_goal THEN 3
             WHEN m.home_team_api_id = t.team_api_id AND m.home_team_goal = m.away_team_goal THEN 1
             WHEN m.away_team_api_id = t.team_api_id AND m.away_team_goal = m.home_team_goal THEN 1 
             ELSE 0 END) AS puntos,
    SUM(CASE WHEN m.home_team_api_id = t.team_api_id THEN m.home_team_goal
             WHEN m.away_team_api_id = t.team_api_id THEN m.away_team_goal ELSE 0 END) AS goles_favor
FROM Team t
JOIN Match m ON t.team_api_id = m.home_team_api_id OR t.team_api_id = m.away_team_api_id
JOIN League l ON m.league_id = l.id
WHERE l.name = 'Spain LIGA BBVA'
AND m.season = '2015/2016'
GROUP BY t.team_long_name
ORDER BY puntos DESC
"""

df = pd.read_sql_query(query, conn)
print(df)

# Gráfico de barras - Puntos por equipo
plt.figure(figsize=(12, 8))
sns.barplot(data=df, x='puntos', y='equipo', palette='Blues_r')
plt.title('LaLiga 2015/2016 - Puntos por equipo', fontsize=14)
plt.xlabel('Puntos')
plt.ylabel('Equipo')
plt.tight_layout()
plt.savefig('laliga_puntos.png', dpi=150)
plt.show()

# Gráfico de dispersión - Goles vs Puntos
plt.figure(figsize=(10, 6))
sns.scatterplot(data=df, x='goles_favor', y='puntos', s=100, color='steelblue')

# Agregar nombre de cada equipo en el gráfico
for i, row in df.iterrows():
    plt.annotate(row['equipo'], (row['goles_favor'], row['puntos']), 
                fontsize=7, ha='left', va='bottom')

plt.title('LaLiga 2015/2016 - Relación Goles vs Puntos', fontsize=14)
plt.xlabel('Goles a Favor')
plt.ylabel('Puntos')
plt.tight_layout()
plt.savefig('laliga_goles_vs_puntos.png', dpi=150)
plt.show()

# Heatmap - Rendimiento equipos Top 10
df_top10 = df.head(10).set_index('equipo')
df_normalizado = (df_top10 - df_top10.min()) / (df_top10.max() - df_top10.min())

plt.figure(figsize=(8, 6))
sns.heatmap(df_normalizado, annot=True, fmt='.2f', cmap='YlOrRd', linewidths=0.5)
plt.title('LaLiga 2015/2016 - Rendimiento Top 10 equipos', fontsize=14)
plt.tight_layout()
plt.savefig('laliga_heatmap.png', dpi=150)
plt.show()
