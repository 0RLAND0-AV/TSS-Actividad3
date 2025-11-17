# Ejercicio3.py
# ==========================================
# CONFIGURACIÓN DE LA SIMULACIÓN (EJERCICIO 3)
# ==========================================
GRID_W = 10                 # Ancho
GRID_H = 10                 # Alto
DENSIDAD_OBSTACULOS = 0.20  # 25% del mapa serán obstáculos (aprox 56 bloques)
NUM_COMIDA = 10             # Cantidad de objetivos
RADIO_VISION = 10           # visión para que planifique mejor
MAX_PASOS = 150
DELAY = 0.001               #Ajustar este tiempo para verla simulacion mas rapida o lenta

# COLORES ESTILO RETRO TERMINAL (MATRIX STYLE)
COLOR_BG = '#0d0d0d'        # Negro casi puro
COLOR_GRID = '#1a1a1a'      # Grid gris muy oscuro
COLOR_WALL = '#33ff00'      # Verde Terminal (Obstáculos)
COLOR_FOOD = '#ff00aa'      # Magenta Neón (Comida)
COLOR_AGENT = '#ffffff'     # Blanco Brillante (Agente)
COLOR_PATH = '#444444'      # Gris para el camino pensado
# ==========================================

import random
import time
from collections import deque
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

class AgenteBFS:
    def __init__(self, x, y, env):
        self.x = x
        self.y = y
        self.env = env
        self.comida_total = 0
        self.plan = []
        self.pasos = 0
        self.desviaciones = 0 

    def buscar_camino(self, obj):
        """Algoritmo BFS para encontrar la ruta más corta"""
        cola = deque([(self.x, self.y, [])])
        vistos = set([(self.x, self.y)])
        
        while cola:
            cx, cy, ruta = cola.popleft()
            if (cx, cy) == obj: return ruta
            
            # Orden aleatorio de exploración para que no se vea robótico siempre igual
            movimientos = [(0,-1,"arr"), (0,1,"abj"), (-1,0,"izq"), (1,0,"der")]
            random.shuffle(movimientos)
            
            for dx, dy, mov in movimientos:
                nx, ny = cx+dx, cy+dy
                if self.env.es_valido(nx, ny) and (nx, ny) not in vistos and not self.env.es_obstaculo(nx, ny):
                    vistos.add((nx, ny))
                    cola.append((nx, ny, ruta + [mov]))
        return []

    def step(self):
        self.pasos += 1
        
        # 1. Re-evaluar: Si tenía un plan, verificar que el objetivo sigue ahí
        # (Por si hubiera competencia en el futuro, buena práctica)
        if self.plan and not self.env.comida: # Si ya no hay comida en el mapa
            self.plan = []

        # 2. Si no hay plan, generar uno nuevo
        if not self.plan:
            comida_visible = self.env.ver_comida(self.x, self.y, RADIO_VISION)
            if comida_visible:
                # Elegir la más cercana (Distancia Manhattan)
                target = min(comida_visible, key=lambda c: abs(c[0]-self.x)+abs(c[1]-self.y))
                self.plan = self.buscar_camino(target)
                if not self.plan: 
                    self.desviaciones += 1 # Intento fallido
            else:
                # Movimiento aleatorio (Wander) si no ve comida o no hay camino
                dirs = ["arr", "abj", "izq", "der"]
                self.plan = [random.choice(dirs)]

        # 3. Actuar
        if self.plan:
            accion = self.plan.pop(0)
            self._mover(accion)
            
            # Comer
            if self.env.comer(self.x, self.y):
                self.comida_total += 1
                self.plan = [] # Objetivo cumplido, borrar plan

    def _mover(self, d):
        nx, ny = self.x, self.y
        if d == "arr": ny -= 1
        elif d == "abj": ny += 1
        elif d == "izq": nx -= 1
        elif d == "der": nx += 1
        
        if self.env.es_valido(nx, ny) and not self.env.es_obstaculo(nx, ny):
            self.x, self.y = nx, ny

class EntornoBFS:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.obstaculos = set()
        self.comida = set()
        self.total_comida_inicial = 0
        
        # --- GENERACIÓN DE OBSTÁCULOS MEJORADA ---
        # Eliminada la "pared central". Ahora usa dispersión aleatoria.
        cantidad_obs = int(w * h * DENSIDAD_OBSTACULOS)
        
        intentos = 0
        while len(self.obstaculos) < cantidad_obs and intentos < 1000:
            intentos += 1
            rx, ry = random.randint(0, w-1), random.randint(0, h-1)
            
            # REGLA DE ORO: No bloquear el inicio (0,0) ni sus vecinos inmediatos
            if (rx <= 1 and ry <= 1):
                continue
                
            self.obstaculos.add((rx, ry))
            
        # --- GENERACIÓN DE COMIDA ---
        while len(self.comida) < NUM_COMIDA:
            x, y = random.randint(0, w-1), random.randint(0, h-1)
            # La comida no puede estar en obstaculos ni en el inicio
            if (x, y) not in self.obstaculos and (x,y) != (0,0): 
                self.comida.add((x, y))
                
        self.total_comida_inicial = len(self.comida)

    def es_valido(self, x, y): return 0 <= x < self.w and 0 <= y < self.h
    def es_obstaculo(self, x, y): return (x, y) in self.obstaculos
    
    def ver_comida(self, x, y, r):
        return [c for c in self.comida if abs(c[0]-x)+abs(c[1]-y) <= r]
        
    def comer(self, x, y):
        if (x, y) in self.comida:
            self.comida.remove((x, y))
            return True
        return False

class GuiRetro:
    def __init__(self, env, ag):
        self.env = env
        self.ag = ag
        # Configuración de ventana oscura - MISMO LAYOUT QUE EJERCICIO 2
        plt.style.use('dark_background')
        self.fig = plt.figure(figsize=(7, 9))
        self.fig.canvas.manager.set_window_title('Ej 3: Agente BFS (Dark Mode)')
        
        # Grid ocupa el 75% arriba, Stats el 25% abajo (IGUAL QUE EJERCICIO 2)
        self.ax_map = self.fig.add_axes([0.05, 0.3, 0.9, 0.65]) 
        self.ax_stat = self.fig.add_axes([0.05, 0.05, 0.9, 0.2])
        self.ax_stat.axis('off')

    def render(self):
        self.ax_map.clear()
        self.ax_map.set_facecolor(COLOR_BG)
        
        # Dibujar Obstaculos (Estilo Pixel/Bloque)
        for (ox, oy) in self.env.obstaculos:
            self.ax_map.add_patch(Rectangle((ox-0.5, oy-0.5), 1, 1, 
                                      facecolor=COLOR_WALL, edgecolor='black', alpha=0.8, zorder=2))

        # Dibujar Comida (Estilo Rombo brillante)
        for (cx, cy) in self.env.comida:
            self.ax_map.plot(cx, cy, marker='D', color=COLOR_FOOD, 
                         markersize=7, markeredgecolor='white', markeredgewidth=0.5, zorder=3)

        # Dibujar Agente
        self.ax_map.add_patch(Rectangle((self.ag.x-0.4, self.ag.y-0.4), 0.8, 0.8, 
                                  color=COLOR_AGENT, zorder=5))
        
        # Grid lines sutiles (IGUAL QUE EJERCICIO 2)
        self.ax_map.set_xticks([x - 0.5 for x in range(self.env.w + 1)])
        self.ax_map.set_yticks([y - 0.5 for y in range(self.env.h + 1)])
        self.ax_map.grid(color=COLOR_GRID, linestyle='-', linewidth=0.5, zorder=1)
        self.ax_map.set_xticklabels([])
        self.ax_map.set_yticklabels([])
        self.ax_map.set_xlim(-0.5, self.env.w - 0.5)
        self.ax_map.set_ylim(-0.5, self.env.h - 0.5)
        self.ax_map.invert_yaxis()

        # Actualizar texto inferior (FORMATO IGUAL QUE EJERCICIO 2)
        self.ax_stat.clear()
        self.ax_stat.axis('off')
        
        estado_agente = "PLANIFICANDO" if self.ag.plan else "BUSCANDO"
        
        stats_txt = (
            f"PASOS: {self.ag.pasos} | OBJETIVOS: {self.ag.comida_total}/{self.env.total_comida_inicial}\n"
            f"---------------------------------------\n"
            f"ESTADO: {estado_agente}\n"
            f"COMIDA RESTANTE: {len(self.env.comida)}"
        )
        self.ax_stat.text(0.5, 0.5, stats_txt, ha='center', va='center', 
                          fontsize=12, fontfamily='monospace', color='white')
        
        plt.pause(DELAY)

# --- EJECUCIÓN PRINCIPAL ---
if __name__ == "__main__":
    # Inicializar entorno y agente
    env = EntornoBFS(GRID_W, GRID_H)
    agente = AgenteBFS(0, 0, env)
    gui = GuiRetro(env, agente)
    
    t_inicio = time.time()
    
    # Bucle de simulación
    for _ in range(MAX_PASOS):
        if not plt.fignum_exists(gui.fig.number): # Si cierran la ventana
            print("\n[!] Simulación abortada por el usuario.")
            break
            
        gui.render()
        agente.step()
        
        if len(env.comida) == 0: # Si comió todo
            break
            
    plt.close() # Cerrar ventana gráfica
    t_final = time.time() - t_inicio

    # --- REPORTE DE DATOS FINAL (Consola) ---
    objetivos_cumplidos = agente.comida_total
    total_objetivos = env.total_comida_inicial
    porcentaje_exito = (objetivos_cumplidos / total_objetivos) * 100 if total_objetivos > 0 else 0
    eficiencia = objetivos_cumplidos / agente.pasos if agente.pasos > 0 else 0
    
    print("\n" + "="*45)
    print("---- RESULTADOS DE LA SIMULACIÓN (EJERCICIO 3) ----")
    print(f"Pasos totales      : {agente.pasos}")
    print(f"Tiempo de ejecución: {t_final:.2f} seg")
    print(f"Objetivos          : {objetivos_cumplidos}/{total_objetivos}")
    print(f"% Cumplimiento     : {porcentaje_exito:.1f}%")
    print("-" * 45)
    print(f"Eficiencia Agente  : {eficiencia:.3f} objetivos/step")
    print(f"Pérdidas (Desvíos) : {agente.desviaciones} recálculos de ruta")
    print("="*45 + "\n")