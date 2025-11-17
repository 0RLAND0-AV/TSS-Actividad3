# ==========================================
# CONFIGURACIÓN DE LA SIMULACIÓN (EJERCICIO 6)
# ==========================================
GRID_W = 10
GRID_H = 10
NUM_RECURSOS = 30
NUM_AGENTES = 3
MAX_PASOS = 250
DELAY = 0.001

# COLORES DARK MODE
BG_COLOR = '#0d0d0d'
GRID_COLOR = '#1a1a1a'
RECURSO_COLOR = '#ffd700'
COLORES_AGENTES = ['#ff1493', '#4169e1', '#32cd32', '#ff8c00', '#9370db']
# ==========================================

import random
import time
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
import numpy as np

class AgenteCompetitivo:
    """Agente que compite por recursos limitados"""
    
    def __init__(self, id, x, y, entorno, color, estrategia='equilibrada'):
        self.id = id
        self.x = x
        self.y = y
        self.entorno = entorno
        self.color = color
        self.estrategia = estrategia
        
        # Recursos
        self.energia = 100
        self.recursos_recolectados = 0
        self.pasos_dados = 0
        self.vivo = True
        self.intentos_fallidos = 0  # Cuando intenta tomar recurso ya tomado
        
        # Configuración por estrategia
        if estrategia == 'agresiva':
            self.radio_vision = 8
            self.gasto_energia = 2
        elif estrategia == 'conservadora':
            self.radio_vision = 4
            self.gasto_energia = 1
        else:  # equilibrada
            self.radio_vision = 6
            self.gasto_energia = 1.5
    
    def percibir(self):
        """Percibe recursos dentro de su radio de visión"""
        return self.entorno.obtener_recursos_cercanos(self.x, self.y, self.radio_vision)
    
    def decidir_objetivo(self, otros_agentes):
        """Decide hacia qué recurso ir, considerando la competencia"""
        recursos_visibles = self.percibir()
        
        if not recursos_visibles:
            return None
        
        # Estrategia agresiva: ir al recurso más cercano
        if self.estrategia == 'agresiva':
            return min(recursos_visibles, 
                      key=lambda r: abs(r[0] - self.x) + abs(r[1] - self.y))
        
        # Estrategia conservadora: evitar recursos cerca de otros
        elif self.estrategia == 'conservadora':
            recursos_seguros = []
            for recurso in recursos_visibles:
                otros_cerca = False
                for otro in otros_agentes:
                    if otro.vivo:
                        dist_otro = abs(recurso[0] - otro.x) + abs(recurso[1] - otro.y)
                        if dist_otro < 3:
                            otros_cerca = True
                            break
                if not otros_cerca:
                    recursos_seguros.append(recurso)
            
            if recursos_seguros:
                return min(recursos_seguros,
                          key=lambda r: abs(r[0] - self.x) + abs(r[1] - self.y))
            return None
        
        # Estrategia equilibrada: balance distancia/competencia
        else:
            mejor_recurso = None
            mejor_puntuacion = float('inf')
            
            for recurso in recursos_visibles:
                dist = abs(recurso[0] - self.x) + abs(recurso[1] - self.y)
                
                competidores = 0
                for otro in otros_agentes:
                    if otro.vivo:
                        dist_otro = abs(recurso[0] - otro.x) + abs(recurso[1] - otro.y)
                        if dist_otro < dist:
                            competidores += 1
                
                puntuacion = dist + competidores * 3
                
                if puntuacion < mejor_puntuacion:
                    mejor_recurso = recurso
                    mejor_puntuacion = puntuacion
            
            return mejor_recurso
    
    def actuar(self, objetivo):
        """Ejecuta movimiento hacia el objetivo"""
        if not self.vivo:
            return
        
        # Gastar energía
        self.energia -= self.gasto_energia
        self.pasos_dados += 1
        
        if self.energia <= 0:
            self.vivo = False
            return
        
        # Recolectar si está sobre recurso
        if self.entorno.hay_recurso(self.x, self.y):
            if self.entorno.recolectar_recurso(self.x, self.y):
                self.recursos_recolectados += 1
                self.energia += 20  # Recuperar energía
            else:
                self.intentos_fallidos += 1
            return
        
        # Moverse hacia objetivo
        if objetivo:
            dx = 1 if objetivo[0] > self.x else -1 if objetivo[0] < self.x else 0
            dy = 1 if objetivo[1] > self.y else -1 if objetivo[1] < self.y else 0
            
            if dx != 0:
                self.x = max(0, min(self.entorno.ancho - 1, self.x + dx))
            elif dy != 0:
                self.y = max(0, min(self.entorno.alto - 1, self.y + dy))
        else:
            # Movimiento aleatorio
            dx = random.choice([-1, 0, 1])
            dy = random.choice([-1, 0, 1])
            self.x = max(0, min(self.entorno.ancho - 1, self.x + dx))
            self.y = max(0, min(self.entorno.alto - 1, self.y + dy))


class EntornoCompetitivo:
    """Entorno con recursos limitados"""
    
    def __init__(self, ancho, alto, recursos_iniciales):
        self.ancho = ancho
        self.alto = alto
        self.recursos = set()
        self.recursos_iniciales = recursos_iniciales
        
        # Generar recursos
        while len(self.recursos) < recursos_iniciales:
            x = random.randint(0, ancho - 1)
            y = random.randint(0, alto - 1)
            self.recursos.add((x, y))
    
    def hay_recurso(self, x, y):
        return (x, y) in self.recursos
    
    def recolectar_recurso(self, x, y):
        if (x, y) in self.recursos:
            self.recursos.remove((x, y))
            return True
        return False
    
    def obtener_recursos_cercanos(self, x, y, radio):
        return [pos for pos in self.recursos 
                if abs(pos[0] - x) + abs(pos[1] - y) <= radio]


class VisualizadorCompetencia:
    """Visualizador estilo dark mode"""
    
    def __init__(self, entorno, agentes):
        self.entorno = entorno
        self.agentes = agentes
        
        plt.style.use('dark_background')
        self.fig = plt.figure(figsize=(7, 9))
        self.fig.canvas.manager.set_window_title('Ej 6: Competencia por Recursos (Dark Mode)')
        
        # Grid 75% arriba, Stats 25% abajo
        self.ax_map = self.fig.add_axes([0.05, 0.3, 0.9, 0.65]) 
        self.ax_stat = self.fig.add_axes([0.05, 0.05, 0.9, 0.2])
        self.ax_stat.axis('off')
    
    def actualizar(self, paso):
        self.ax_map.clear()
        self.ax_map.set_facecolor(BG_COLOR)
        
        # Dibujar recursos
        for (rx, ry) in self.entorno.recursos:
            self.ax_map.scatter(rx, ry, c=RECURSO_COLOR, marker='*', s=150,
                              edgecolors='white', linewidths=0.8, zorder=3)
        
        # Dibujar agentes
        for agente in self.agentes:
            if agente.vivo:
                # Agente
                self.ax_map.add_patch(Circle((agente.x, agente.y), 0.35,
                                            color=agente.color, zorder=4))
                self.ax_map.text(agente.x, agente.y, str(agente.id),
                               ha='center', va='center',
                               fontsize=9, fontweight='bold',
                               color='black', zorder=5)
                
                # Barra de energía
                barra_w = 0.7
                barra_h = 0.12
                energia_pct = agente.energia / 100
                
                # Fondo rojo
                self.ax_map.add_patch(Rectangle((agente.x - barra_w/2, agente.y - 0.6),
                                               barra_w, barra_h,
                                               facecolor='#660000', zorder=6))
                
                # Energía actual
                if energia_pct > 0:
                    if energia_pct > 0.5:
                        color_e = '#00ff00'
                    elif energia_pct > 0.25:
                        color_e = '#ffaa00'
                    else:
                        color_e = '#ff0000'
                    
                    self.ax_map.add_patch(Rectangle((agente.x - barra_w/2, agente.y - 0.6),
                                                   barra_w * energia_pct, barra_h,
                                                   facecolor=color_e, zorder=7))
            else:
                # Agente muerto
                self.ax_map.text(agente.x, agente.y, '✖',
                               ha='center', va='center',
                               fontsize=16, color='#ff0000', zorder=3)
        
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
        
        agentes_vivos = sum(1 for a in self.agentes if a.vivo)
        recursos_restantes = len(self.entorno.recursos)
        
        # Ranking
        ranking = sorted(self.agentes, key=lambda a: a.recursos_recolectados, reverse=True)
        lider = ranking[0]
        
        stats_txt = (
            f"PASO: {paso} | VIVOS: {agentes_vivos}/{len(self.agentes)} | RECURSOS: {recursos_restantes}/{self.entorno.recursos_iniciales}\n"
            f"---------------------------------------\n"
            f"LÍDER: Agente {lider.id} ({lider.estrategia[:3].upper()}) - {lider.recursos_recolectados} recursos\n"
            f"RANKING: "
        )
        
        # Mini ranking
        ranking_str = " | ".join([f"A{a.id}:{a.recursos_recolectados}" for a in ranking[:3]])
        stats_txt += ranking_str
        
        self.ax_stat.text(0.5, 0.5, stats_txt, ha='center', va='center',
                         fontsize=10, fontfamily='monospace', color='white')
        
        plt.pause(DELAY)


def simular_competencia():
    """Ejecuta la simulación del ejercicio 6"""
    
    entorno = EntornoCompetitivo(GRID_W, GRID_H, NUM_RECURSOS)
    agentes = []
    
    estrategias = ['agresiva', 'conservadora', 'equilibrada']
    
    # Crear agentes
    for i in range(NUM_AGENTES):
        x = random.randint(0, entorno.ancho - 1)
        y = random.randint(0, entorno.alto - 1)
        color = COLORES_AGENTES[i % len(COLORES_AGENTES)]
        estrategia = estrategias[i % len(estrategias)]
        agentes.append(AgenteCompetitivo(i + 1, x, y, entorno, color, estrategia))
    
    visualizador = VisualizadorCompetencia(entorno, agentes)
    
    t_inicio = time.time()
    
    for paso in range(1, MAX_PASOS + 1):
        if not plt.fignum_exists(visualizador.fig.number):
            print("\n[!] Simulación abortada por el usuario.")
            break
        
        # Cada agente decide y actúa
        for agente in agentes:
            if agente.vivo:
                otros = [a for a in agentes if a.id != agente.id]
                objetivo = agente.decidir_objetivo(otros)
                agente.actuar(objetivo)
        
        visualizador.actualizar(paso)
        
        # Condiciones de salida
        agentes_vivos = [a for a in agentes if a.vivo]
        if len(agentes_vivos) == 0:
            break
        if len(entorno.recursos) == 0:
            break
    
    t_final = time.time() - t_inicio
    plt.close()
    
    # ==========================================
    # REPORTE FINAL
    # ==========================================
    total_recolectado = sum(a.recursos_recolectados for a in agentes)
    total_pasos = sum(a.pasos_dados for a in agentes)
    agentes_vivos = sum(1 for a in agentes if a.vivo)
    porcentaje_recolectado = (total_recolectado / entorno.recursos_iniciales) * 100
    
    print("\n" + "="*60)
    print("---- Resultados de la Simulación (EJERCICIO 6) ----")
    print(f"Pasos totales (suma)    : {total_pasos}")
    print(f"Tiempo total            : {t_final:.2f}s")
    print(f"Número de Objetivos     : {total_recolectado}/{entorno.recursos_iniciales}")
    print(f"% Objetivos cumplidos   : {porcentaje_recolectado:.1f}%")
    print("-" * 60)
    print(f"Recursos recolectados   : {total_recolectado}")
    print(f"Recursos restantes      : {len(entorno.recursos)}")
    print(f"Agentes supervivientes  : {agentes_vivos}/{len(agentes)}")
    print("-" * 60)
    print("RANKING FINAL:")
    
    ranking = sorted(agentes, key=lambda a: a.recursos_recolectados, reverse=True)
    for i, agente in enumerate(ranking):
        estado = "VIVO" if agente.vivo else "MUERTO"
        eficiencia = agente.recursos_recolectados / agente.pasos_dados if agente.pasos_dados > 0 else 0
        print(f"  {i+1}. Agente {agente.id} ({agente.estrategia.upper():12}):")
        print(f"     - Recursos: {agente.recursos_recolectados}")
        print(f"     - Energía final: {agente.energia:.1f}")
        print(f"     - Eficiencia: {eficiencia:.3f} recursos/step")
        print(f"     - Intentos fallidos: {agente.intentos_fallidos}")
        print(f"     - Estado: {estado}")
    
    print("-" * 60)
    print("ANÁLISIS POR ESTRATEGIA:")
    
    estrategias_stats = {}
    for agente in agentes:
        if agente.estrategia not in estrategias_stats:
            estrategias_stats[agente.estrategia] = {
                'total': 0, 'vivos': 0, 'recursos': 0, 'energia': 0
            }
        estrategias_stats[agente.estrategia]['total'] += 1
        if agente.vivo:
            estrategias_stats[agente.estrategia]['vivos'] += 1
        estrategias_stats[agente.estrategia]['recursos'] += agente.recursos_recolectados
        estrategias_stats[agente.estrategia]['energia'] += agente.energia
    
    for estrategia, stats in sorted(estrategias_stats.items()):
        promedio_recursos = stats['recursos'] / stats['total']
        promedio_energia = stats['energia'] / stats['total']
        tasa_supervivencia = (stats['vivos'] / stats['total']) * 100
        print(f"\n  {estrategia.upper()}:")
        print(f"    - Supervivencia: {stats['vivos']}/{stats['total']} ({tasa_supervivencia:.0f}%)")
        print(f"    - Recursos promedio: {promedio_recursos:.1f}")
        print(f"    - Energía promedio final: {promedio_energia:.1f}")
    
    # Ganador
    ganador = ranking[0]
    print(f"\n🏆 GANADOR: Agente {ganador.id} ({ganador.estrategia.upper()}) "
          f"con {ganador.recursos_recolectados} recursos!")
    
    print("="*60 + "\n")


if __name__ == "__main__":
    simular_competencia()