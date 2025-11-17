# ==========================================
# CONFIGURACIÓN DE LA SIMULACIÓN (EJERCICIO 5)
# ==========================================
GRID_W = 15
GRID_H = 12
NUM_CLUSTERS = 5
COMIDA_POR_CLUSTER = 10
TAMANO_REGION = 3
MAX_PASOS = 500
DELAY = 0.1

# COLORES DARK MODE
BG_COLOR = '#0d0d0d'
GRID_COLOR = "#4d4949"
COMIDA_COLOR = '#ff00aa'
AGENT_COLOR = '#00bcd4'
# ==========================================

import random
import time
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.colors import LinearSegmentedColormap
from collections import defaultdict

class MemoriaEspacial:
    """Estructura para almacenar información espacial sobre el entorno"""
    
    def __init__(self, tamano_region=3):
        self.tamano_region = tamano_region
        self.regiones = defaultdict(lambda: {'visitas': 0, 'comida': 0, 'densidad': 0.0})
    
    def obtener_region(self, x, y):
        """Convierte coordenadas del mundo a coordenadas de región"""
        rx = x // self.tamano_region
        ry = y // self.tamano_region
        return (rx, ry)
    
    def registrar_visita(self, x, y, encontro_comida=False):
        """Registra una visita y actualiza estadísticas"""
        region = self.obtener_region(x, y)
        self.regiones[region]['visitas'] += 1
        
        if encontro_comida:
            self.regiones[region]['comida'] += 1
        
        # Actualizar densidad
        visitas = self.regiones[region]['visitas']
        comida = self.regiones[region]['comida']
        self.regiones[region]['densidad'] = comida / visitas if visitas > 0 else 0.0
    
    def obtener_densidad(self, x, y):
        """Obtiene la densidad de comida de una región"""
        region = self.obtener_region(x, y)
        return self.regiones[region]['densidad']
    
    def obtener_mejor_region(self):
        """Encuentra la región con mayor densidad"""
        if not self.regiones:
            return None
        
        mejor_region = max(
            self.regiones.items(),
            key=lambda item: item[1]['densidad']
        )
        
        return mejor_region[0] if mejor_region[1]['densidad'] > 0 else None
    
    def obtener_estadisticas(self):
        """Retorna resumen de estadísticas"""
        if not self.regiones:
            return {'regiones_exploradas': 0, 'total_visitas': 0, 
                   'total_comida': 0, 'densidad_promedio': 0}
        
        total_visitas = sum(r['visitas'] for r in self.regiones.values())
        total_comida = sum(r['comida'] for r in self.regiones.values())
        
        return {
            'regiones_exploradas': len(self.regiones),
            'total_visitas': total_visitas,
            'total_comida': total_comida,
            'densidad_promedio': total_comida / total_visitas if total_visitas > 0 else 0
        }

class AgenteConAprendizaje:
    """Agente que aprende sobre la distribución de comida"""
    
    def __init__(self, x, y, entorno, tamano_region=3):
        self.x = x
        self.y = y
        self.entorno = entorno
        self.memoria = MemoriaEspacial(tamano_region)
        self.comida_recolectada = 0
        self.epsilon = 0.4  # 40% exploración inicial
        self.pasos_totales = 0
        self.objetivo_actual = None
        self.modo_actual = "explorando"  # "explorando" o "explotando"
    
    def percibir(self):
        """Percibe si hay comida en la posición actual"""
        return self.entorno.hay_comida(self.x, self.y)
    
    def decidir_estrategia(self):
        """Decide entre exploración y explotación (epsilon-greedy)"""
        if random.random() < self.epsilon:
            return 'explorar'
        else:
            return 'explotar'
    
    def seleccionar_objetivo_explotacion(self):
        """Selecciona objetivo en región con mayor densidad"""
        mejor_region = self.memoria.obtener_mejor_region()
        
        if mejor_region is None:
            return self.seleccionar_objetivo_exploracion()
        
        rx, ry = mejor_region
        tamano = self.memoria.tamano_region
        
        x = rx * tamano + random.randint(0, tamano - 1)
        y = ry * tamano + random.randint(0, tamano - 1)
        
        x = max(0, min(x, self.entorno.ancho - 1))
        y = max(0, min(y, self.entorno.alto - 1))
        
        return (x, y)
    
    def seleccionar_objetivo_exploracion(self):
        """Selecciona objetivo aleatorio para exploración"""
        x = random.randint(0, self.entorno.ancho - 1)
        y = random.randint(0, self.entorno.alto - 1)
        return (x, y)
    
    def decidir_y_actuar(self):
        """Ciclo completo de decisión y acción"""
        # Percibir
        hay_comida = self.percibir()
        
        # Registrar en memoria
        self.memoria.registrar_visita(self.x, self.y, hay_comida)
        
        # Recolectar comida
        if hay_comida:
            if self.entorno.recolectar_comida(self.x, self.y):
                self.comida_recolectada += 1
                self.objetivo_actual = None
        
        # Decidir nuevo objetivo
        if self.objetivo_actual is None or (self.x, self.y) == self.objetivo_actual:
            estrategia = self.decidir_estrategia()
            
            if estrategia == 'explotar':
                self.modo_actual = "explotando"
                self.objetivo_actual = self.seleccionar_objetivo_explotacion()
            else:
                self.modo_actual = "explorando"
                self.objetivo_actual = self.seleccionar_objetivo_exploracion()
        
        # Moverse
        self.mover_hacia_objetivo()
        self.pasos_totales += 1
        
        # Decay epsilon (menos exploración con el tiempo)
        self.epsilon = max(0.05, self.epsilon * 0.995)
    
    def mover_hacia_objetivo(self):
        """Mueve el agente hacia su objetivo"""
        if self.objetivo_actual is None:
            return
        
        dx = 0 if self.objetivo_actual[0] == self.x else (1 if self.objetivo_actual[0] > self.x else -1)
        dy = 0 if self.objetivo_actual[1] == self.y else (1 if self.objetivo_actual[1] > self.y else -1)
        
        if dx != 0 and dy != 0:
            if random.random() < 0.5:
                self.x += dx
            else:
                self.y += dy
        elif dx != 0:
            self.x += dx
        elif dy != 0:
            self.y += dy
        
        self.x = max(0, min(self.x, self.entorno.ancho - 1))
        self.y = max(0, min(self.y, self.entorno.alto - 1))

class EntornoConDistribucionComida:
    """Entorno donde la comida se distribuye en clusters"""
    
    def __init__(self, ancho, alto, num_clusters=5, comida_por_cluster=10):
        self.ancho = ancho
        self.alto = alto
        self.comida = set()
        
        # Generar clusters
        for _ in range(num_clusters):
            cx = random.randint(2, ancho - 3)
            cy = random.randint(2, alto - 3)
            
            for _ in range(comida_por_cluster):
                offset_x = int(random.gauss(0, 2))
                offset_y = int(random.gauss(0, 2))
                
                x = max(0, min(cx + offset_x, ancho - 1))
                y = max(0, min(cy + offset_y, alto - 1))
                
                self.comida.add((x, y))
        
        self.comida_inicial = len(self.comida)
    
    def hay_comida(self, x, y):
        return (x, y) in self.comida
    
    def recolectar_comida(self, x, y):
        if (x, y) in self.comida:
            self.comida.remove((x, y))
            return True
        return False

class VisualizadorAprendizaje:
    """Visualizador con mapa de calor de aprendizaje"""
    
    def __init__(self, entorno, agente):
        self.entorno = entorno
        self.agente = agente
        
        plt.style.use('dark_background')
        self.fig = plt.figure(figsize=(7, 9))
        self.fig.canvas.manager.set_window_title('Ej 5: Memoria Espacial (Dark Mode)')
        
        # Grid 75% arriba, Stats 25% abajo
        self.ax_map = self.fig.add_axes([0.05, 0.3, 0.9, 0.65]) 
        self.ax_stat = self.fig.add_axes([0.05, 0.05, 0.9, 0.2])
        self.ax_stat.axis('off')
        
        # Colormap para el mapa de calor (negro -> rojo -> amarillo)
        colors = ['#000000', '#330000', '#660000', '#990000', '#cc0000', '#ff3300', '#ff6600', '#ffcc00']
        self.cmap = LinearSegmentedColormap.from_list('heatmap', colors)
    
    def actualizar(self, paso):
        self.ax_map.clear()
        self.ax_map.set_facecolor(BG_COLOR)
        
        # Crear matriz de densidades para el mapa de calor
        densidad_grid = np.zeros((self.entorno.alto, self.entorno.ancho))
        for y in range(self.entorno.alto):
            for x in range(self.entorno.ancho):
                densidad_grid[y, x] = self.agente.memoria.obtener_densidad(x, y)
        
        # Dibujar mapa de calor de densidad aprendida
        self.ax_map.imshow(densidad_grid, cmap=self.cmap, alpha=0.6, 
                          extent=[-0.5, self.entorno.ancho-0.5, self.entorno.alto-0.5, -0.5],
                          vmin=0, vmax=0.5, zorder=1)
        
        # Dibujar línea hacia objetivo
        if self.agente.objetivo_actual:
            ox, oy = self.agente.objetivo_actual
            self.ax_map.plot([self.agente.x, ox], [self.agente.y, oy],
                           color='#00ff00', linestyle='--', linewidth=1.5, alpha=0.4, zorder=2)
        
        # Dibujar comida
        for (cx, cy) in self.entorno.comida:
            self.ax_map.plot(cx, cy, marker='D', color=COMIDA_COLOR,
                           markersize=7, markeredgecolor='white',
                           markeredgewidth=0.5, zorder=3)
        
        # Dibujar agente
        self.ax_map.scatter(self.agente.x, self.agente.y, c=AGENT_COLOR,
                          s=200, marker='o', edgecolors='white', zorder=4)
        
        # Grid
        self.ax_map.set_xticks([x - 0.5 for x in range(self.entorno.ancho + 1)])
        self.ax_map.set_yticks([y - 0.5 for y in range(self.entorno.alto + 1)])
        self.ax_map.grid(color=GRID_COLOR, linestyle='-', linewidth=0.5, zorder=0)
        self.ax_map.set_xticklabels([])
        self.ax_map.set_yticklabels([])
        self.ax_map.set_xlim(-0.5, self.entorno.ancho - 0.5)
        self.ax_map.set_ylim(-0.5, self.entorno.alto - 0.5)
        self.ax_map.invert_yaxis()
        
        # Panel de estadísticas
        self.ax_stat.clear()
        self.ax_stat.axis('off')
        
        stats = self.agente.memoria.obtener_estadisticas()
        
        stats_txt = (
            f"PASO: {paso} | COMIDA: {self.agente.comida_recolectada}/{self.entorno.comida_inicial} | EPSILON: {self.agente.epsilon:.3f}\n"
            f"---------------------------------------\n"
            f"MODO: {self.agente.modo_actual.upper()} | REGIONES: {stats['regiones_exploradas']}\n"
            f"DENSIDAD APRENDIDA: {stats['densidad_promedio']:.3f}"
        )
        self.ax_stat.text(0.5, 0.5, stats_txt, ha='center', va='center',
                         fontsize=11, fontfamily='monospace', color='white')
        
        plt.pause(DELAY)

def simular_agente_con_aprendizaje():
    """Ejecuta la simulación"""
    
    entorno = EntornoConDistribucionComida(GRID_W, GRID_H, NUM_CLUSTERS, COMIDA_POR_CLUSTER)
    agente = AgenteConAprendizaje(GRID_W//2, GRID_H//2, entorno, TAMANO_REGION)
    gui = VisualizadorAprendizaje(entorno, agente)
    
    t_inicio = time.time()
    
    for paso in range(1, MAX_PASOS + 1):
        if not plt.fignum_exists(gui.fig.number):
            print("\n[!] Simulación abortada por el usuario.")
            break
        
        gui.actualizar(paso)
        agente.decidir_y_actuar()
        
        if len(entorno.comida) == 0:
            break
    
    t_final = time.time() - t_inicio
    plt.close()
    
    # ==========================================
    # REPORTE FINAL
    # ==========================================
    stats = agente.memoria.obtener_estadisticas()
    porcentaje_cumplimiento = (agente.comida_recolectada / entorno.comida_inicial) * 100
    eficiencia = agente.comida_recolectada / agente.pasos_totales if agente.pasos_totales > 0 else 0
    
    print("\n" + "="*60)
    print("---- Resultados de la Simulación (EJERCICIO 5) ----")
    print(f"Pasos totales           : {agente.pasos_totales}")
    print(f"Tiempo total            : {t_final:.2f}s")
    print(f"Número de Objetivos     : {agente.comida_recolectada}/{entorno.comida_inicial}")
    print(f"% Objetivos cumplidos   : {porcentaje_cumplimiento:.1f}%")
    print("-" * 60)
    print(f"Comida recolectada      : {agente.comida_recolectada}")
    print(f"Comida restante         : {len(entorno.comida)}")
    print(f"Eficiencia              : {eficiencia:.3f} comida/step")
    print("-" * 60)
    print("APRENDIZAJE (Memoria Espacial):")
    print(f"Regiones exploradas     : {stats['regiones_exploradas']}")
    print(f"Total visitas registradas: {stats['total_visitas']}")
    print(f"Densidad promedio aprendida: {stats['densidad_promedio']:.3f}")
    print(f"Epsilon final           : {agente.epsilon:.3f}")
    
    mejor_region = agente.memoria.obtener_mejor_region()
    if mejor_region:
        densidad = agente.memoria.regiones[mejor_region]['densidad']
        print(f"Mejor región encontrada : {mejor_region} (densidad: {densidad:.3f})")
    
    print("-" * 60)
    print("ANÁLISIS:")
    if porcentaje_cumplimiento > 80:
        print("  ✓ Excelente desempeño en recolección")
    elif porcentaje_cumplimiento > 60:
        print("  ✓ Buen desempeño en recolección")
    else:
        print("  • Desempeño mejorable")
    
    if stats['densidad_promedio'] > 0.15:
        print("  ✓ Aprendizaje efectivo: identificó áreas productivas")
    else:
        print("  • Aprendizaje en progreso")
    
    print("="*60 + "\n")

if __name__ == "__main__":
    simular_agente_con_aprendizaje()