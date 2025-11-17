# ==========================================
# CONFIGURACIÓN DE LA SIMULACIÓN (EJERCICIO 4)
# ==========================================
GRID_W = 12
GRID_H = 12
NUM_COMIDA = 30
NUM_AGENTES = 2
MAX_PASOS = 200
DELAY = 0.3
RADIO_VISION = 8

# COLORES DARK MODE
BG_COLOR = '#0d0d0d'
GRID_COLOR = "#4e4c4c"
COMIDA_COLOR = '#ff00aa'
COLORES_AGENTES = ['#00bcd4', '#4caf50', '#ffeb3b', '#ff5722', '#9c27b0']
# ==========================================

import random
import time
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

class AgenteCooperativo:
    """Agente que se comunica con otros para evitar ir al mismo objetivo"""
    
    def __init__(self, id, x, y, entorno, color):
        self.id = id
        self.x = x
        self.y = y
        self.entorno = entorno
        self.color = color
        self.comida_recolectada = 0
        self.objetivo = None
        self.objetivos_reservados = set()
        self.mensajes = []
        self.pasos_dados = 0
        self.movimientos_exploracion = 0  # Movimientos sin objetivo
        self.conflictos_evitados = 0      # Veces que cambió objetivo por comunicación

    def enviar_mensaje(self, destinatarios, tipo, contenido):
        """Envía un mensaje a otros agentes"""
        for agente in destinatarios:
            if agente.id != self.id:
                agente.recibir_mensaje(self.id, tipo, contenido)

    def recibir_mensaje(self, remitente, tipo, contenido):
        """Recibe un mensaje de otro agente"""
        self.mensajes.append({
            'de': remitente,
            'tipo': tipo,
            'contenido': contenido
        })

    def procesar_mensajes(self):
        """Procesa mensajes recibidos"""
        self.objetivos_reservados.clear()
        
        for msg in self.mensajes:
            if msg['tipo'] == 'objetivo_reservado':
                self.objetivos_reservados.add(msg['contenido'])
        
        self.mensajes.clear()

    def percibir(self):
        """Percibe comida cercana"""
        return self.entorno.obtener_comida_cercana(self.x, self.y, radio=RADIO_VISION)

    def decidir_objetivo(self, otros_agentes):
        """Decide hacia qué comida ir, evitando objetivos de otros"""
        # Procesar comunicaciones
        objetivo_anterior = self.objetivo
        self.procesar_mensajes()
        
        # Percibir comida
        comida_visible = self.percibir()
        
        # Filtrar comida que ya tiene otro agente como objetivo
        comida_disponible = [c for c in comida_visible 
                            if c not in self.objetivos_reservados]
        
        if comida_disponible:
            self.objetivo = min(comida_disponible,
                              key=lambda c: abs(c[0] - self.x) + abs(c[1] - self.y))
            
            # Detectar si hubo conflicto evitado
            if objetivo_anterior and objetivo_anterior != self.objetivo:
                if objetivo_anterior in self.objetivos_reservados:
                    self.conflictos_evitados += 1
            
            # Informar a otros agentes sobre nuestro objetivo
            self.enviar_mensaje(otros_agentes, 'objetivo_reservado', self.objetivo)
        else:
            self.objetivo = None

    def actuar(self):
        """Ejecuta movimiento hacia el objetivo"""
        self.pasos_dados += 1
        
        if self.objetivo:
            # ¿Ya llegó?
            if (self.x, self.y) == self.objetivo:
                if self.entorno.recolectar_comida(self.x, self.y):
                    self.comida_recolectada += 1
                self.objetivo = None
            else:
                # Moverse hacia el objetivo
                dx = 1 if self.objetivo[0] > self.x else -1 if self.objetivo[0] < self.x else 0
                dy = 1 if self.objetivo[1] > self.y else -1 if self.objetivo[1] < self.y else 0

                if dx != 0:
                    nueva_x = self.x + dx
                    if self.entorno.es_valido(nueva_x, self.y):
                        self.x = nueva_x
                elif dy != 0:
                    nueva_y = self.y + dy
                    if self.entorno.es_valido(self.x, nueva_y):
                        self.y = nueva_y
        else:
            # Movimiento aleatorio (exploración)
            self.movimientos_exploracion += 1
            direccion = random.choice([(0, 1), (0, -1), (1, 0), (-1, 0)])
            nx, ny = self.x + direccion[0], self.y + direccion[1]
            if self.entorno.es_valido(nx, ny):
                self.x, self.y = nx, ny


class EntornoMultiAgente:
    """Entorno para múltiples agentes"""

    def __init__(self, ancho, alto, num_comida):
        self.ancho = ancho
        self.alto = alto
        self.comida = set()
        self.total_comida_inicial = num_comida
        
        # Generar comida
        while len(self.comida) < num_comida:
            x = random.randint(0, ancho - 1)
            y = random.randint(0, alto - 1)
            self.comida.add((x, y))

    def es_valido(self, x, y):
        """Verifica si la coordenada es válida"""
        return 0 <= x < self.ancho and 0 <= y < self.alto

    def obtener_comida_cercana(self, x, y, radio):
        """Retorna comida dentro del radio"""
        return [pos for pos in self.comida 
                if abs(pos[0] - x) + abs(pos[1] - y) <= radio]

    def recolectar_comida(self, x, y):
        """Recolecta comida de una posición"""
        if (x, y) in self.comida:
            self.comida.remove((x, y))
            return True
        return False


class VisualizadorDarkMode:
    """Visualizador estilo dark mode (como Ejercicio 3)"""
    
    def __init__(self, entorno, agentes):
        self.entorno = entorno
        self.agentes = agentes
        
        plt.style.use('dark_background')
        self.fig = plt.figure(figsize=(7, 9))
        self.fig.canvas.manager.set_window_title('Ej 4: Comunicación Multi-Agente (Dark Mode)')
        
        # Grid 75% arriba, Stats 25% abajo
        self.ax_map = self.fig.add_axes([0.05, 0.3, 0.9, 0.65]) 
        self.ax_stat = self.fig.add_axes([0.05, 0.05, 0.9, 0.2])
        self.ax_stat.axis('off')

    def actualizar(self, paso):
        self.ax_map.clear()
        self.ax_map.set_facecolor(BG_COLOR)
        
        # Dibujar líneas de objetivo (agente -> objetivo)
        for agente in self.agentes:
            if agente.objetivo and agente.objetivo in self.entorno.comida:
                ox, oy = agente.objetivo
                self.ax_map.plot([agente.x, ox], [agente.y, oy], 
                                color=agente.color, linestyle='--', 
                                linewidth=1.5, alpha=0.4, zorder=1)

        # Dibujar Comida
        for (cx, cy) in self.entorno.comida:
            self.ax_map.plot(cx, cy, marker='D', color=COMIDA_COLOR, 
                           markersize=8, markeredgecolor='white', 
                           markeredgewidth=0.5, zorder=3)

        # Dibujar Agentes
        for agente in self.agentes:
            self.ax_map.add_patch(Circle((agente.x, agente.y), 0.35, 
                                        color=agente.color, zorder=4))
            self.ax_map.text(agente.x, agente.y, str(agente.id), 
                           ha='center', va='center', 
                           fontsize=9, fontweight='bold', 
                           color='black', zorder=5)
        
        # Grid lines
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
        
        total_recolectado = sum(a.comida_recolectada for a in self.agentes)
        objetivos_activos = sum(1 for a in self.agentes if a.objetivo)
        total_conflictos = sum(a.conflictos_evitados for a in self.agentes)
        
        stats_txt = (
            f"PASO: {paso} | COMIDA: {total_recolectado}/{self.entorno.total_comida_inicial}\n"
            f"---------------------------------------\n"
            f"AGENTES ACTIVOS: {objetivos_activos}/{len(self.agentes)} | CONFLICTOS EVITADOS: {total_conflictos}\n"
            f"COMIDA RESTANTE: {len(self.entorno.comida)}"
        )
        self.ax_stat.text(0.5, 0.5, stats_txt, ha='center', va='center', 
                         fontsize=11, fontfamily='monospace', color='white')
        
        plt.pause(DELAY)


def simular_comunicacion_agentes():
    """Ejecuta la simulación del ejercicio 4"""
    
    entorno = EntornoMultiAgente(GRID_W, GRID_H, NUM_COMIDA)
    agentes = []
    
    # Crear agentes en posiciones aleatorias
    for i in range(NUM_AGENTES):
        x = random.randint(0, entorno.ancho - 1)
        y = random.randint(0, entorno.alto - 1)
        color = COLORES_AGENTES[i % len(COLORES_AGENTES)]
        agentes.append(AgenteCooperativo(i + 1, x, y, entorno, color))
    
    visualizador = VisualizadorDarkMode(entorno, agentes)
    
    t_inicio = time.time()
    
    for paso in range(1, MAX_PASOS + 1):
        if not plt.fignum_exists(visualizador.fig.number):
            print("\n[!] Simulación abortada por el usuario.")
            break
        
        # Cada agente decide su objetivo comunicándose
        for agente in agentes:
            otros = [a for a in agentes if a.id != agente.id]
            agente.decidir_objetivo(otros)
        
        # Cada agente actúa
        for agente in agentes:
            agente.actuar()
        
        # Actualizar visualización
        visualizador.actualizar(paso)
        
        # Condición de salida
        if len(entorno.comida) == 0:
            break
    
    t_final = time.time() - t_inicio
    plt.close()
    
    # ==========================================
    # REPORTE FINAL DETALLADO
    # ==========================================
    total_recolectado = sum(a.comida_recolectada for a in agentes)
    total_pasos = sum(a.pasos_dados for a in agentes)
    total_conflictos = sum(a.conflictos_evitados for a in agentes)
    total_exploracion = sum(a.movimientos_exploracion for a in agentes)
    porcentaje_cumplimiento = (total_recolectado / entorno.total_comida_inicial) * 100
    eficiencia_global = total_recolectado / total_pasos if total_pasos > 0 else 0
    
    print("\n" + "="*60)
    print("---- Resultados de la Simulación (EJERCICIO 4) ----")
    print(f"Pasos totales (suma)    : {total_pasos}")
    print(f"Tiempo total            : {t_final:.2f}s")
    print(f"Número de Objetivos     : {total_recolectado}/{entorno.total_comida_inicial}")
    print(f"% Objetivos cumplidos   : {porcentaje_cumplimiento:.1f}%")
    print("-" * 60)
    print(f"Comida recolectada      : {total_recolectado}")
    print(f"Eficiencia global       : {eficiencia_global:.3f} comida/step")
    print(f"Conflictos evitados     : {total_conflictos} (por comunicación)")
    print(f"Movimientos exploración : {total_exploracion}")
    print("-" * 60)
    print("Detalle por Agente:")
    for agente in agentes:
        eff = agente.comida_recolectada / agente.pasos_dados if agente.pasos_dados > 0 else 0
        print(f"  Agente {agente.id}:")
        print(f"    - Comida recolectada: {agente.comida_recolectada}")
        print(f"    - Pasos dados: {agente.pasos_dados}")
        print(f"    - Eficiencia: {eff:.3f} comida/step")
        print(f"    - Conflictos evitados: {agente.conflictos_evitados}")
    print("="*60 + "\n")


if __name__ == "__main__":
    simular_comunicacion_agentes()