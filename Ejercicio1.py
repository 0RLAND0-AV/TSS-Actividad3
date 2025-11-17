# ==========================================
# CONFIGURACIÓN DE LA SIMULACIÓN
# ==========================================
ANCHO_GRID = 10      # Ancho del entorno
ALTO_GRID = 10       # Alto del entorno
NUM_SUCIEDAD = 5    # Cantidad inicial de basura
MAX_PASOS = 150      # Límite de pasos para la simulación
TIEMPO_ESPERA = 0.01    # Velocidad de la animación (segundos)

# Estilo Visual (DARK MODE)
BG_COLOR = '#2b2b2b'
GRID_COLOR = '#404040'
VISITED_COLOR = '#383838'
AGENT_COLOR = '#00bcd4'
DIRT_COLOR = '#ffeb3b'
PASSING_COLOR = '#ff5722'  # Color naranja cuando está de pasada
# ==========================================

import random
import time
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

class AgenteLimpiadorConMemoria:
  def __init__(self, x, y):
    self.x = x
    self.y = y
    self.suciedad_limpiada = 0
    self.lugares_visitados = set()
    self.lugares_visitados.add((x, y))
    self.pasos_dados = 0
    self.pasadas_en_limpio = 0  # Contador de veces que pasa por celdas limpias
    self.estado_actual = "EXPLORANDO"  # Estados: EXPLORANDO, LIMPIANDO, DE_PASADA

  def percibir(self, entorno):
    return entorno.hay_suciedad(self.x, self.y)

  def decidir_y_actuar(self, percepcion, entorno):
    self.pasos_dados += 1
    
    if percepcion:
      self.estado_actual = "LIMPIANDO"
      return "limpiar"
    else:
      # Verificar si está pasando por una celda ya visitada y limpia
      if (self.x, self.y) in self.lugares_visitados:
        self.pasadas_en_limpio += 1
        self.estado_actual = "DE_PASADA"
      else:
        self.estado_actual = "EXPLORANDO"
      
      # Lógica: Preferir casillas no visitadas vecinas
      movimientos = [("arriba", 0, -1), ("abajo", 0, 1), 
              ("izquierda", -1, 0), ("derecha", 1, 0)]
      random.shuffle(movimientos) # Mezclar para aleatoriedad
      
      opciones_no_visitadas = []
      opciones_visitadas = []

      for direccion, dx, dy in movimientos:
        nx, ny = self.x + dx, self.y + dy
        if entorno.es_valido(nx, ny):
          if (nx, ny) not in self.lugares_visitados:
            opciones_no_visitadas.append(direccion)
          else:
            opciones_visitadas.append(direccion)
      
      # Prioridad a lo no visitado
      if opciones_no_visitadas:
        return opciones_no_visitadas[0]
      elif opciones_visitadas:
        # Aquí obligatoriamente pasa por celdas ya limpias
        return opciones_visitadas[0]
      return "esperar"

  def registrar_visita(self):
    self.lugares_visitados.add((self.x, self.y))

class EntornoGrid:
  def __init__(self, ancho, alto, num_suciedad):
    self.ancho = ancho
    self.alto = alto
    self.suciedad = set()
    self.total_suciedad_inicial = num_suciedad
    
    while len(self.suciedad) < num_suciedad:
      self.suciedad.add((random.randint(0, ancho-1), random.randint(0, alto-1)))

  def es_valido(self, x, y):
    return 0 <= x < self.ancho and 0 <= y < self.alto

  def hay_suciedad(self, x, y):
    return (x, y) in self.suciedad

  def limpiar(self, x, y):
    if (x, y) in self.suciedad:
      self.suciedad.remove((x, y))
      return True
    return False

  def mover_agente(self, agente, direccion):
    dx, dy = 0, 0
    if direccion == "arriba": dy = -1
    elif direccion == "abajo": dy = 1
    elif direccion == "izquierda": dx = -1
    elif direccion == "derecha": dx = 1
    
    nx, ny = agente.x + dx, agente.y + dy
    if self.es_valido(nx, ny):
      agente.x, agente.y = nx, ny

class VisualizadorDarkMode:
  def __init__(self, entorno, agente):
    self.entorno = entorno
    self.agente = agente
    # Layout vertical: Mapa arriba, Estadísticas abajo (IGUAL QUE EJ. 2 Y 3)
    plt.style.use('dark_background')
    self.fig = plt.figure(figsize=(7, 9))
    self.fig.canvas.manager.set_window_title('Ej 1: Agente con Memoria (Dark Mode)')
    
    # Grid ocupa el 75% arriba, Stats el 25% abajo
    self.ax_map = self.fig.add_axes([0.05, 0.3, 0.9, 0.65]) 
    self.ax_stat = self.fig.add_axes([0.05, 0.05, 0.9, 0.2])
    self.ax_stat.axis('off')

  def actualizar(self):
    self.ax_map.clear()
    self.ax_map.set_facecolor(BG_COLOR)
    
    # Dibujar celdas visitadas con rastro sutil
    for (vx, vy) in self.agente.lugares_visitados:
      r = Rectangle((vx-0.5, vy-0.5), 1, 1, color=VISITED_COLOR, zorder=1)
      self.ax_map.add_patch(r)

    # Resaltar celda actual según el estado
    color_celda_actual = BG_COLOR
    if self.agente.estado_actual == "LIMPIANDO":
      color_celda_actual = '#4caf50'  # Verde para limpieza
    elif self.agente.estado_actual == "DE_PASADA":
      color_celda_actual = PASSING_COLOR  # Naranja para pasada
    
    r_actual = Rectangle((self.agente.x-0.5, self.agente.y-0.5), 1, 1, 
               color=color_celda_actual, alpha=0.3, zorder=2)
    self.ax_map.add_patch(r_actual)

    # Grid lines sutiles
    self.ax_map.set_xticks([x - 0.5 for x in range(self.entorno.ancho + 1)])
    self.ax_map.set_yticks([y - 0.5 for y in range(self.entorno.alto + 1)])
    self.ax_map.grid(color=GRID_COLOR, linestyle='-', linewidth=0.5, zorder=2)
    self.ax_map.set_xticklabels([])
    self.ax_map.set_yticklabels([])
    self.ax_map.set_xlim(-0.5, self.entorno.ancho - 0.5)
    self.ax_map.set_ylim(-0.5, self.entorno.alto - 0.5)
    self.ax_map.invert_yaxis()

    # Dibujar Suciedad
    for (sx, sy) in self.entorno.suciedad:
      self.ax_map.scatter(sx, sy, c=DIRT_COLOR, marker='s', s=150, zorder=3)

    # Dibujar Agente
    self.ax_map.scatter(self.agente.x, self.agente.y, c=AGENT_COLOR, s=200, 
             marker='o', edgecolors='white', zorder=4)

    # Panel de estadísticas inferior
    self.ax_stat.clear()
    self.ax_stat.axis('off')
    
    # Determinar mensaje de estado detallado
    if self.agente.estado_actual == "LIMPIANDO":
      estado_msg = "LIMPIANDO BASURA"
    elif self.agente.estado_actual == "DE_PASADA":
      estado_msg = "DE PASADA (Celda limpia)"
    else:
      estado_msg = "EXPLORANDO"
    
    stats_txt = (
      f"PASOS: {self.agente.pasos_dados} | BASURA LIMPIADA: {self.agente.suciedad_limpiada}/{self.entorno.total_suciedad_inicial}\n"
      f"---------------------------------------\n"
      f"ESTADO: {estado_msg}\n"
      f"PASADAS EN LIMPIO: {self.agente.pasadas_en_limpio} | BASURA RESTANTE: {len(self.entorno.suciedad)}"
    )
    self.ax_stat.text(0.5, 0.5, stats_txt, ha='center', va='center', 
              fontsize=12, fontfamily='monospace', color='white')
    
    plt.pause(TIEMPO_ESPERA)

# --- EJECUCIÓN ---
if __name__ == "__main__":
  entorno = EntornoGrid(ANCHO_GRID, ALTO_GRID, NUM_SUCIEDAD)
  agente = AgenteLimpiadorConMemoria(0, 0)
  gui = VisualizadorDarkMode(entorno, agente)
  
  start_time = time.time()
  
  for i in range(MAX_PASOS):
    if not plt.fignum_exists(gui.fig.number): break
    
    gui.actualizar()
    
    # Lógica Agente
    percepcion = agente.percibir(entorno)
    accion = agente.decidir_y_actuar(percepcion, entorno)
    
    if accion == "limpiar":
      if entorno.limpiar(agente.x, agente.y):
        agente.suciedad_limpiada += 1
    else:
      entorno.mover_agente(agente, accion)
      agente.registrar_visita()
      
    if len(entorno.suciedad) == 0: break

  end_time = time.time()
  plt.close() # Cerrar ventana para mostrar reporte

  # --- REPORTE FINAL ---
  total_celdas = ANCHO_GRID * ALTO_GRID
  celdas_visitadas = len(agente.lugares_visitados)
  eficiencia = agente.suciedad_limpiada / agente.pasos_dados if agente.pasos_dados > 0 else 0

  print("\n" + "="*40)
  print("---- Resultados de la Simulación (Ej. 1) ----")
  print(f"Pasos totales    : {agente.pasos_dados}")
  print(f"Tiempo total     : {end_time - start_time:.2f}s")
  print(f"Objetivos cumplidos: {agente.suciedad_limpiada}/{entorno.total_suciedad_inicial} basuras")
  print(f"% Cumplimiento   : {(agente.suciedad_limpiada/entorno.total_suciedad_inicial)*100:.1f}%")
  print("-" * 40)
  print(f"Eficiencia     : {eficiencia:.2f} basuras/paso")
  print(f"Cobertura entorno  : {celdas_visitadas}/{total_celdas} ({celdas_visitadas/total_celdas*100:.1f}%)")
  print(f"Pasadas en limpio  : {agente.pasadas_en_limpio} (veces que pasó por celdas ya limpias)")
  print("="*40 + "\n")