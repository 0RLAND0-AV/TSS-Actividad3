# ==========================================
# CONFIGURACIÓN DE LA SIMULACIÓN
# ==========================================
ANCHO_GRID = 12
ALTO_GRID = 12
CANTIDAD_SUCIEDAD = {
    'leve': 6,      # Valor 1
    'moderada': 4,  # Valor 2
    'severa': 3,    # Valor 3
    'toxica': 2     # Valor 5
}
MAX_PASOS = 150
TIEMPO_ESPERA = 0.05
RADIO_VISION = 4

# Estilo Visual (DARK MODE)
BG_COLOR = '#2b2b2b'       # Fondo gris oscuro
GRID_COLOR = '#404040'     # Líneas grid
VISITED_COLOR = '#383838'  # Color rastro sutil
AGENT_COLOR = '#00bcd4'    # Cyan neón

# Configuración Tipos de Suciedad (Color y Forma del marcador)
# s=cuadrado, ^=triangulo, *=estrella, p=pentagono
TIPOS_CONFIG = {
    'leve':     {'val': 1, 't': 1, 'col': '#8bc34a', 'm': 's'}, # Verde claro, Cuadrado
    'moderada': {'val': 2, 't': 2, 'col': '#ffeb3b', 'm': '^'}, # Amarillo, Triangulo
    'severa':   {'val': 3, 't': 3, 'col': '#ff9800', 'm': 'p'}, # Naranja, Pentagono
    'toxica':   {'val': 5, 't': 4, 'col': '#f44336', 'm': '*'}  # Rojo, Estrella
}
# ==========================================

import random
import time
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

class AgenteLimpiadorAvanzado:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.suciedad_limpiada = {k: 0 for k in TIPOS_CONFIG}
        self.puntos = 0
        self.visitados = set([(x, y)])
        self.limpiando = None
        self.tiempo_restante = 0
        self.pasos = 0

    def percibir(self, entorno):
        return entorno.obtener_suciedad(self.x, self.y)

    def decidir_y_actuar(self, percepcion, entorno):
        self.pasos += 1
        
        # 1. Si está ocupado, seguir
        if self.tiempo_restante > 0:
            return "limpiando"
        
        # 2. Si hay suciedad aquí, empezar
        if percepcion:
            self.limpiando = percepcion
            self.tiempo_restante = TIPOS_CONFIG[percepcion]['t']
            return "empezar_limpiar"
            
        # 3. Buscar suciedad valiosa cercana
        cercana = entorno.suciedad_cercana(self.x, self.y, RADIO_VISION)
        if cercana:
            # Ordenar: Primero por valor (desc), luego por distancia (asc)
            cercana.sort(key=lambda s: (-TIPOS_CONFIG[s[2]]['val'], abs(s[0]-self.x)+abs(s[1]-self.y)))
            obj = cercana[0]
            return self._mover_hacia(obj[0], obj[1])
            
        # 4. Exploración mejorada (Evitar atascos)
        return self._explorar_inteligente(entorno)

    def _mover_hacia(self, tx, ty):
        if tx > self.x: return "derecha"
        if tx < self.x: return "izquierda"
        if ty > self.y: return "abajo"
        if ty < self.y: return "arriba"
        return None

    def _explorar_inteligente(self, entorno):
        # Busca casillas no visitadas en un radio pequeño
        posibles = []
        dirs = [("arriba", 0, -1), ("abajo", 0, 1), ("izq", -1, 0), ("der", 1, 0)]
        
        for d, dx, dy in dirs:
            nx, ny = self.x + dx, self.y + dy
            if entorno.es_valido(nx, ny):
                score = random.random() # Base aleatoria
                if (nx, ny) not in self.visitados:
                    score += 10 # Gran prioridad a lo nuevo
                else:
                    # Penalizar si ya fui ahí recientemente (simple heurística)
                    score -= 0.5 
                posibles.append((score, d))
        
        posibles.sort(reverse=True) # Elige el mayor score
        return posibles[0][1] if posibles else "esperar"

    def registrar_visita(self):
        self.visitados.add((self.x, self.y))

class Entorno:
    def __init__(self, w, h, counts):
        self.w = w
        self.h = h
        self.suciedad = {}
        self.total_inicial = 0
        
        for tipo, cant in counts.items():
            c = 0
            while c < cant:
                x, y = random.randint(0, w-1), random.randint(0, h-1)
                if (x, y) not in self.suciedad:
                    self.suciedad[(x, y)] = tipo
                    self.total_inicial += 1
                    c += 1

    def es_valido(self, x, y): return 0 <= x < self.w and 0 <= y < self.h
    def obtener_suciedad(self, x, y): return self.suciedad.get((x, y))
    
    def limpiar(self, x, y):
        if (x, y) in self.suciedad:
            t = self.suciedad.pop((x, y))
            return t
        return None

    def suciedad_cercana(self, x, y, r):
        res = []
        for (sx, sy), t in self.suciedad.items():
            if abs(sx-x) + abs(sy-y) <= r:
                res.append((sx, sy, t))
        return res
        
    def mover(self, ag, d):
        nx, ny = ag.x, ag.y
        if d == "arriba": ny -= 1
        elif d == "abajo": ny += 1
        elif d == "izquierda" or d == "izq": nx -= 1
        elif d == "derecha" or d == "der": nx += 1
        if self.es_valido(nx, ny):
            ag.x, ag.y = nx, ny

# --- VISUALIZACIÓN DARK MODE ---
class VisualizadorDark:
    def __init__(self, env, ag):
        self.env = env
        self.ag = ag
        # Layout vertical: Gráfico arriba, Estadísticas abajo (usando subplot_mosaic o gridspec simple)
        plt.style.use('dark_background')
        self.fig = plt.figure(figsize=(7, 9))
        self.fig.canvas.manager.set_window_title('Ej 2: Agente Avanzado (Dark Mode)')
        
        # Grid ocupa el 75% arriba, Stats el 25% abajo
        self.ax_map = self.fig.add_axes([0.05, 0.3, 0.9, 0.65]) 
        self.ax_stat = self.fig.add_axes([0.05, 0.05, 0.9, 0.2])
        self.ax_stat.axis('off')

    def draw(self):
        self.ax_map.clear()
        self.ax_map.set_facecolor(BG_COLOR)
        
        # Dibujar rastro
        for (vx, vy) in self.ag.visitados:
            r = Rectangle((vx-0.5, vy-0.5), 1, 1, color=VISITED_COLOR, zorder=1)
            self.ax_map.add_patch(r)

        # Grid lines sutiles
        self.ax_map.set_xticks([x - 0.5 for x in range(self.env.w + 1)])
        self.ax_map.set_yticks([y - 0.5 for y in range(self.env.h + 1)])
        self.ax_map.grid(color=GRID_COLOR, linestyle='-', linewidth=0.5, zorder=2)
        self.ax_map.set_xticklabels([])
        self.ax_map.set_yticklabels([])
        self.ax_map.set_xlim(-0.5, self.env.w - 0.5)
        self.ax_map.set_ylim(-0.5, self.env.h - 0.5)
        self.ax_map.invert_yaxis()

        # Dibujar Suciedad (Scatter plot es mas rapido y facil para formas)
        for (sx, sy), t in self.env.suciedad.items():
            cfg = TIPOS_CONFIG[t]
            self.ax_map.scatter(sx, sy, c=cfg['col'], marker=cfg['m'], s=150, zorder=3, label=t)

        # Dibujar Agente
        self.ax_map.scatter(self.ag.x, self.ag.y, c=AGENT_COLOR, s=200, marker='o', edgecolors='white', zorder=4)
        if self.ag.tiempo_restante > 0:
             self.ax_map.text(self.ag.x, self.ag.y, str(self.ag.tiempo_restante), 
                              color='black', ha='center', va='center', fontweight='bold', zorder=5)

        # Actualizar texto inferior
        self.ax_stat.clear()
        self.ax_stat.axis('off')
        stats_txt = (
            f"PASOS: {self.ag.pasos} | PUNTOS: {self.ag.puntos}\n"
            f"---------------------------------------\n"
            f"ESTADO: {'LIMPIANDO ('+str(self.ag.tiempo_restante)+')' if self.ag.tiempo_restante>0 else 'BUSCANDO'}\n"
            f"SUCIEDAD RESTANTE: {len(self.env.suciedad)}"
        )
        self.ax_stat.text(0.5, 0.5, stats_txt, ha='center', va='center', 
                          fontsize=12, fontfamily='monospace', color='white')
        
        plt.pause(TIEMPO_ESPERA)

# --- MAIN ---
if __name__ == "__main__":
    env = Entorno(ANCHO_GRID, ALTO_GRID, CANTIDAD_SUCIEDAD)
    agente = AgenteLimpiadorAvanzado(0, 0)
    vis = VisualizadorDark(env, agente)
    
    start_t = time.time()
    
    for _ in range(MAX_PASOS):
        if not plt.fignum_exists(vis.fig.number): break
        vis.draw()
        
        per = agente.percibir(env)
        accion = agente.decidir_y_actuar(per, env)
        
        if accion == "empezar_limpiar": pass
        elif accion == "limpiando":
            agente.tiempo_restante -= 1
            if agente.tiempo_restante == 0:
                t = env.limpiar(agente.x, agente.y)
                if t: 
                    agente.suciedad_limpiada[t] += 1
                    agente.puntos += TIPOS_CONFIG[t]['val']
        elif accion in ["arriba", "abajo", "izquierda", "izq", "derecha", "der"]:
            env.mover(agente, accion)
            agente.registrar_visita()
            
        if len(env.suciedad) == 0: break
        
    total_t = time.time() - start_t
    plt.close() # Cerrar ventana para mostrar reporte en consola limpio
    
    # REPORTE FINAL SOLICITADO
    limpiadas_totales = sum(agente.suciedad_limpiada.values())
    print("\n" + "="*40)
    print("---- Resultados de la Simulación (Ej. 2) ----")
    print(f"Pasos totales      : {agente.pasos}")
    print(f"Tiempo total       : {total_t:.2f}s")
    print(f"Puntuación Final   : {agente.puntos}")
    print(f"Progreso Objetivos : {limpiadas_totales}/{env.total_inicial} ({limpiadas_totales/env.total_inicial*100:.1f}%)")
    print("-" * 40)
    print("Detalle por tipo:")
    for t, c in agente.suciedad_limpiada.items():
        print(f"  - {t.capitalize()}: {c}")
    print(f"Porcentaje visitado: {len(agente.visitados)/(ANCHO_GRID*ALTO_GRID)*100:.1f}%")
    print("="*40 + "\n")