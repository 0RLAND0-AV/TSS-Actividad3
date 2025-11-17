# ==========================================
# CONFIGURACIÓN DE LA SIMULACIÓN
# ==========================================
GRID_W = 15
GRID_H = 15
NUM_OBSTACULOS_EXTRA = 15
NUM_COMIDA = 10
RADIO_VISION = 10
MAX_PASOS = 200
DELAY = 0.05

# Colores Estilo RETRO TERMINAL
COLOR_BG = '#000000'        # Negro absoluto
COLOR_LINES = '#003300'     # Verde muy oscuro
COLOR_WALL = '#00FF00'      # Verde Matrix brillante (Muros)
COLOR_FOOD = '#FF00FF'      # Magenta digital (Comida)
COLOR_AGENT = '#FFFFFF'     # Blanco (Agente)
COLOR_PATH = '#333333'      # Gris oscuro (Camino planificado)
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
        self.desviaciones = 0 # Veces que tuvo que replanificar o falló

    def buscar_camino(self, obj):
        cola = deque([(self.x, self.y, [])])
        vistos = set([(self.x, self.y)])
        
        while cola:
            cx, cy, ruta = cola.popleft()
            if (cx, cy) == obj: return ruta
            
            for dx, dy, mov in [(0,-1,"arr"), (0,1,"abj"), (-1,0,"izq"), (1,0,"der")]:
                nx, ny = cx+dx, cy+dy
                if self.env.es_valido(nx, ny) and (nx, ny) not in vistos and not self.env.es_obstaculo(nx, ny):
                    vistos.add((nx, ny))
                    cola.append((nx, ny, ruta + [mov]))
        return []

    def step(self):
        self.pasos += 1
        # 1. Si no hay plan, buscar comida
        if not self.plan:
            comida = self.env.ver_comida(self.x, self.y, RADIO_VISION)
            if comida:
                # Elegir la más cercana (Manhattan)
                target = min(comida, key=lambda c: abs(c[0]-self.x)+abs(c[1]-self.y))
                self.plan = self.buscar_camino(target)
                if not self.plan: self.desviaciones += 1 # No encontró camino
            else:
                # Movimiento aleatorio si no ve nada
                dirs = ["arr", "abj", "izq", "der"]
                self.plan = [random.choice(dirs)]

        # 2. Actuar (Ejecutar siguiente paso del plan)
        if self.plan:
            accion = self.plan.pop(0)
            self._mover(accion)
            
            # 3. Comer si hay
            if self.env.comer(self.x, self.y):
                self.comida_total += 1
                self.plan = [] # Resetear plan al comer

    def _mover(self, d):
        nx, ny = self.x, self.y
        if d == "arr": ny -= 1
        elif d == "abj": ny += 1
        elif d == "izq": nx -= 1
        elif d == "der": nx += 1
        
        # Confianza ciega en el BFS, pero validamos limites por seguridad del random
        if self.env.es_valido(nx, ny) and not self.env.es_obstaculo(nx, ny):
            self.x, self.y = nx, ny

class EntornoBFS:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.obstaculos = set()
        self.comida = set()
        self.total_comida_inicial = 0
        
        # Muros fijos (Estilo laberinto simple)
        for i in range(2, w-2): self.obstaculos.add((i, h//2))
        for i in range(NUM_OBSTACULOS_EXTRA):
            self.obstaculos.add((random.randint(0,w-1), random.randint(0,h-1)))
            
        # Comida (evitando muros)
        while len(self.comida) < NUM_COMIDA:
            x, y = random.randint(0,w-1), random.randint(0,h-1)
            if (x, y) not in self.obstaculos: self.comida.add((x, y))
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
        plt.style.use('dark_background')
        # Layout vertical simple
        self.fig, self.ax = plt.subplots(figsize=(8, 8))
        self.fig.canvas.manager.set_window_title('SYSTEM_MONITOR_V3.0 [Ej 3]')

    def render(self):
        self.ax.clear()
        self.ax.set_facecolor(COLOR_BG)
        
        # Dibujar Obstaculos (estilo bloque sólido)
        for (ox, oy) in self.env.obstaculos:
            self.ax.add_patch(Rectangle((ox-0.5, oy-0.5), 1, 1, color=COLOR_WALL))
            # Efecto "X" dentro del muro
            self.ax.plot([ox-0.5, ox+0.5], [oy-0.5, oy+0.5], color='black', lw=1)
            
        # Dibujar Comida (Diamantes)
        for (cx, cy) in self.env.comida:
            self.ax.plot(cx, cy, marker='D', color=COLOR_FOOD, markersize=8)

        # Dibujar Agente (Cuadrado blanco con borde)
        self.ax.add_patch(Rectangle((self.ag.x-0.4, self.ag.y-0.4), 0.8, 0.8, color=COLOR_AGENT))
        
        # Config Grid
        self.ax.set_xlim(-0.5, self.env.w - 0.5)
        self.ax.set_ylim(-0.5, self.env.h - 0.5)
        self.ax.invert_yaxis()
        self.ax.grid(color=COLOR_LINES, linewidth=0.5)
        
        # Stats en el título (estilo terminal)
        info = f"STATUS: RUNNING | STEP: {self.ag.pasos:03d} | FOOD: {self.ag.comida_total}/{self.env.total_comida_inicial}"
        self.ax.set_title(info, fontfamily='monospace', color=COLOR_WALL, fontweight='bold')
        self.ax.set_xlabel("SECURE CONNECTION ESTABLISHED...", fontfamily='monospace', fontsize=8, color='gray')
        
        plt.pause(DELAY)

# --- MAIN BLOCK ---
if __name__ == "__main__":
    env = EntornoBFS(GRID_W, GRID_H)
    agente = AgenteBFS(0, 0, env)
    gui = GuiRetro(env, agente)
    
    t_start = time.time()
    
    for _ in range(MAX_PASOS):
        if not plt.fignum_exists(gui.fig.number): break
        gui.render()
        agente.step()
        
        if len(env.comida) == 0: break
        
    plt.close()
    t_total = time.time() - t_start

    # REPORTE FINAL
    eficiencia = agente.pasos / agente.comida_total if agente.comida_total > 0 else 0
    
    print("\n" + "="*40)
    print("---- Resultados de la Simulación (Ej. 3) ----")
    print(f"Pasos totales      : {agente.pasos}")
    print(f"Tiempo total       : {t_total:.2f}s")
    print(f"Comida Recolectada : {agente.comida_total}/{env.total_comida_inicial}")
    print(f"% de éxito         : {(agente.comida_total/env.total_comida_inicial)*100:.1f}%")
    print("-" * 40)
    print(f"Coste por objetivo : {eficiencia:.2f} pasos/comida")
    print(f"Fallos ruta (Reroute): {agente.desviaciones}")
    print("="*40 + "\n")