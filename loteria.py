
import flet as ft
import os
import json 
import random
from pathlib import Path

ARCHIVO_PUNTAJE = "highscore.txt"
ARCHIVO_PREGUNTAS = "preguntas.json"

def cargar_puntaje_maximo():
    if os.path.exists(ARCHIVO_PUNTAJE):
        with open(ARCHIVO_PUNTAJE, "r") as f:
            try:
                return int(f.read().strip())
            except ValueError:
                return 0
    return 0

def guardar_puntaje_maximo(nuevo_puntaje):
    puntaje_actual = cargar_puntaje_maximo()
    if nuevo_puntaje > puntaje_actual:
        with open(ARCHIVO_PUNTAJE, "w") as f:
            f.write(str(nuevo_puntaje))

def cargar_preguntas():
    #carga las preguntas a json
    
    ruta_base = Path(__file__).resolve().parent
    ruta_completa_json = ruta_base / ARCHIVO_PREGUNTAS
    
    print(f"Buscando preguntas en: {ruta_completa_json}")
    
    try:
        # abre el archivo con utf8
        with open(ruta_completa_json, "r", encoding="utf-8") as f:
            datos = json.load(f)
            print("Preguntas cargadas exitosamente.")
            return datos
    except FileNotFoundError:
        print("\n" + "*"*50)
        print(f"El archivo '{ARCHIVO_PREGUNTAS}' no fue encontrado en la ruta esperada.")
        print("Ambos archivos deben estar en el mismo directorio.")
        print("*"*50 + "\n")
        return []
    except json.JSONDecodeError as e:
        print("\n" + "*"*50)
        print(f"El formato JSON es inválido o la codificación es incorrecta.")
        print(f"Detalle del error JSON: {e}")
        print("Revisa que todas las comas, llaves y comillas dobles sean correctas.")
        print("*"*50 + "\n")
        return []
    except Exception as e:
        print(f"Ocurrió un error inesperado al cargar las preguntas: {e}")
        return []

# carga las preguntas al iniciar el programa
PREGUNTAS_ORDENADAS = cargar_preguntas()
TOTAL_PREGUNTAS = len(PREGUNTAS_ORDENADAS)

#logica del juego con flet
def main(page: ft.Page):
    page.title = "Trivia Progresiva: Dificultad Imposible"
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.window_width = 400
    page.window_height = 550
    
   #si no tiene preguntas muestra un mensaje con el error
    if TOTAL_PREGUNTAS == 0:
        page.add(
            ft.Text("No se pudo cargar el archivo de preguntas.", color=ft.Colors.RED_900, size=24),
            ft.Text("Revisa la consola para más detalles sobre el error (FileNotFoundError o JSONDecodeError)."),
        )
        page.update()
        return

    puntaje = 0
    puntaje_maximo = cargar_puntaje_maximo()
    pregunta_actual_index = 0

    # controles de UI
    titulo = ft.Text(
        "Trivia Imposible", 
        size=30, 
        weight=ft.FontWeight.BOLD, 
        color=ft.Colors.RED_ACCENT_700
    )
    lbl_puntaje = ft.Text(
        f"Puntaje: {puntaje}", 
        size=20, 
        weight=ft.FontWeight.BOLD, 
        color=ft.Colors.GREEN_700
    )
    lbl_max_puntaje = ft.Text(
        f"Récord: {puntaje_maximo}", 
        size=14, 
        color=ft.Colors.BLUE_GREY_400
    )
    lbl_pregunta = ft.Text(
        "Pregunta:", 
        size=18, 
        weight=ft.FontWeight.BOLD, 
        text_align=ft.TextAlign.CENTER
    )
    controles_opciones = ft.Column()
    lbl_resultado = ft.Text("", size=18, weight=ft.FontWeight.BOLD)
    
    # colores para los botones
    COLORES_OPCIONES = [
        ft.Colors.CYAN_700, 
        ft.Colors.TEAL_700, 
        ft.Colors.INDIGO_700, 
        ft.Colors.PURPLE_700
    ]
    
    # boton de reinicio
    btn_reiniciar = ft.ElevatedButton(
        text="Reiniciar Desafío",
        on_click=lambda e: reiniciar_juego(),
        icon=ft.Icons.REFRESH,
        style=ft.ButtonStyle(bgcolor=ft.Colors.BLACK12, color=ft.Colors.BLACK)
    )

    def reiniciar_juego():
        nonlocal puntaje, pregunta_actual_index
        
        guardar_puntaje_maximo(puntaje)
        puntaje = 0
        pregunta_actual_index = 0

        # carga el record en un archivo
        nonlocal puntaje_maximo
        puntaje_maximo = cargar_puntaje_maximo()
        
        # actualiza la UI
        lbl_resultado.value = "Perder tiene una ventaja: Se aprende de los errores"
        lbl_resultado.color = ft.Colors.BLUE_GREY_400
        controles_opciones.visible = True 
        cargar_pregunta()
        actualizar_ui()
        page.update()

    def actualizar_ui():
        #actualiza la pantalla con los puntos
        lbl_puntaje.value = f"Puntaje: {puntaje}"
        lbl_max_puntaje.value = f"Récord: {puntaje_maximo}"
        page.update()

    def mostrar_mensaje_final():
        # muestra el mensaje de victoria
        controles_opciones.visible = False
        lbl_pregunta.value = "Lo logro senior"
        lbl_pregunta.color = ft.Colors.YELLOW_ACCENT_700
        
        lbl_resultado.value = f"Puntaje final: {puntaje}"
        lbl_resultado.color = ft.Colors.GREEN_ACCENT_700
            
        guardar_puntaje_maximo(puntaje)
        actualizar_ui()
        
        page.update()

    def respuesta_seleccionada(e):
        # maneja la logica cuando se selecciona la respuesta
        nonlocal puntaje, pregunta_actual_index
        
        pregunta = PREGUNTAS_ORDENADAS[pregunta_actual_index]
        respuesta_correcta = pregunta["respuesta"]
        puntos_base = pregunta["puntos"]
        
        opcion_elegida = e.control.text 

        if opcion_elegida == respuesta_correcta:
            puntaje += puntos_base
            lbl_resultado.value = f"Ganaste {puntos_base} puntos."
            lbl_resultado.color = ft.Colors.GREEN_ACCENT_400

            pregunta_actual_index += 1
            actualizar_ui()

            if pregunta_actual_index >= TOTAL_PREGUNTAS:
                mostrar_mensaje_final()
            else:
                cargar_pregunta()

        else:
            # se reinicia el juego al fallar
            mensaje = f"La respuesta correcta era '{respuesta_correcta}'."
            lbl_resultado.color = ft.Colors.RED_ACCENT_400
            lbl_resultado.value = f"{mensaje} juego reiniciado (Puntaje: 0)"
            reiniciar_juego()
            
            
    def cargar_pregunta():
        # actualiza la UI con nuevas preguntas
        
        if pregunta_actual_index < TOTAL_PREGUNTAS:
            pregunta_data = PREGUNTAS_ORDENADAS[pregunta_actual_index]
            
            # el nivel de dificultad se lee con JSON
            dificultad = pregunta_data.get("nivel", "DESCONOCIDO")
            # asigna el color por el nivel  de dificultad
            if "III" in dificultad:
                color_dif = ft.Colors.RED_500
            elif "II" in dificultad:
                color_dif = ft.Colors.ORANGE_500
            else:
                color_dif = ft.Colors.YELLOW_500

            # muestra la dificultad y los puntos
            lbl_pregunta.value = f"Nivel {dificultad} ({pregunta_data['puntos']} Pts): {pregunta_data['pregunta']}"
            lbl_pregunta.color = color_dif 
            
            # reemplaza los botones con colores
            opciones_botones = []
            # baraja las respuestas
            opciones_barajadas = pregunta_data["opciones"][:]
            random.shuffle(opciones_barajadas)
            
            for i, opcion in enumerate(opciones_barajadas):
                btn = ft.ElevatedButton(
                    text=opcion, 
                    on_click=respuesta_seleccionada,
                    width=300,
                    style=ft.ButtonStyle(
                        bgcolor=COLORES_OPCIONES[i % len(COLORES_OPCIONES)], 
                        color=ft.Colors.WHITE
                    )
                )
                opciones_botones.append(btn)

            controles_opciones.controls = opciones_botones 
            page.update()

    # aniade los controles a la pagina
    page.add(
        ft.Container(
            content=ft.Column(
                [
                    titulo,
                    lbl_puntaje,
                    lbl_max_puntaje,
                    ft.Divider(),
                    lbl_pregunta,
                    ft.Container(height=10),
                    controles_opciones,
                    ft.Container(height=10),
                    lbl_resultado,
                    ft.Container(height=20),
                    btn_reiniciar
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER
            ),
            alignment=ft.alignment.center
        )
    )
    
    # se inicia el juego
    reiniciar_juego() 
    
# inicia la aplicacion con flet
ft.app(target=main)