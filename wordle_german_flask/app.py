from flask import Flask, render_template, request, redirect, url_for, session
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "cambia-esta-clave-para-produccion")

PALABRA_SECRETA = "GERMAN"
MAX_INTENTOS = 5


def evaluar_intento(palabra):
    """Devuelve el color de cada letra: verde, naranja o gris."""
    colores = ["gris"] * 6
    letras_restantes = {}

    # Primero marcamos las letras que están en la posición correcta.
    for i, letra in enumerate(palabra):
        if letra == PALABRA_SECRETA[i]:
            colores[i] = "verde"
        else:
            letras_restantes[PALABRA_SECRETA[i]] = (
                letras_restantes.get(PALABRA_SECRETA[i], 0) + 1
            )

    # Después marcamos las letras correctas en otra posición.
    for i, letra in enumerate(palabra):
        if colores[i] == "verde":
            continue
        if letras_restantes.get(letra, 0) > 0:
            colores[i] = "naranja"
            letras_restantes[letra] -= 1

    return colores


def nuevo_juego():
    session["intentos"] = []
    session["estado"] = "jugando"
    session["mensaje"] = "Tenés 5 intentos para adivinar."


@app.route("/", methods=["GET", "POST"])
def inicio():
    if "intentos" not in session:
        nuevo_juego()

    if request.method == "POST":
        accion = request.form.get("accion", "probar")

        if accion == "reiniciar":
            nuevo_juego()
            return redirect(url_for("inicio"))

        if session["estado"] == "jugando":
            palabra = request.form.get("palabra", "").strip().upper()

            if len(palabra) != 6 or not palabra.isalpha() or not palabra.isascii():
                session["mensaje"] = "Escribí una palabra de 6 letras (A-Z)."
            else:
                colores = evaluar_intento(palabra)
                intentos = session["intentos"]
                intentos.append({"palabra": palabra, "colores": colores})
                session["intentos"] = intentos

                if palabra == PALABRA_SECRETA:
                    session["estado"] = "ganado"
                    session["mensaje"] = "¡Ganaste! ¡Adivinaste GERMAN!"
                elif len(intentos) >= MAX_INTENTOS:
                    session["estado"] = "perdido"
                    session["mensaje"] = "¡Se terminaron los intentos! La palabra era GERMAN."
                else:
                    restantes = MAX_INTENTOS - len(intentos)
                    session["mensaje"] = f"Te quedan {restantes} intentos."

        return redirect(url_for("inicio"))

    intentos = session["intentos"]
    filas_vacias = MAX_INTENTOS - len(intentos)

    return render_template(
        "index.html",
        intentos=intentos,
        filas_vacias=filas_vacias,
        mensaje=session["mensaje"],
        terminado=session["estado"] != "jugando",
        ganado=session["estado"] == "ganado",
        restantes=MAX_INTENTOS - len(intentos),
    )


if __name__ == "__main__":
    app.run(debug=True)
