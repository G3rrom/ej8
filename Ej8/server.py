from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import sqlite3

app = Flask(__name__, static_folder="static", template_folder="templates")
CORS(app)

def get_db_connection():
    conn = sqlite3.connect("cine.db")
    conn.row_factory = sqlite3.Row
    return conn

# Ruta principal - servir el cliente HTML
@app.route("/")
def home():
    return render_template("cliente.html")

# GET - obtener todas las películas
@app.route("/peliculas", methods=["GET"])
def obtener_peliculas():
    try:
        conn = get_db_connection()
        peliculas = conn.execute("SELECT * FROM peliculas ORDER BY id DESC").fetchall()
        conn.close()
        return jsonify([dict(pelicula) for pelicula in peliculas]), 200
    except Exception as e:
        return jsonify({"error": f"Error al obtener películas: {str(e)}"}), 500

# GET - obtener una película específica
@app.route("/peliculas/<int:pelicula_id>", methods=["GET"])
def obtener_pelicula(pelicula_id):
    try:
        conn = get_db_connection()
        pelicula = conn.execute("SELECT * FROM peliculas WHERE id = ?", (pelicula_id,)).fetchone()
        conn.close()
        
        if pelicula is None:
            return jsonify({"error": "Película no encontrada"}), 404
        
        return jsonify(dict(pelicula)), 200
    except Exception as e:
        return jsonify({"error": f"Error al obtener película: {str(e)}"}), 500

# POST - agregar nueva película
@app.route("/peliculas", methods=["POST"])
def agregar_pelicula():
    try:
        datos = request.get_json()
        
        # Validaciones
        titulo = datos.get("titulo", "").strip()
        genero = datos.get("genero", "").strip()
        duracion = datos.get("duracion")
        estado = datos.get("estado", "").strip()
        
        if not titulo:
            return jsonify({"error": "El título no puede estar vacío"}), 400
        
        if not genero:
            return jsonify({"error": "El género no puede estar vacío"}), 400
        
        if not duracion or not isinstance(duracion, int) or duracion <= 0:
            return jsonify({"error": "La duración debe ser un número positivo"}), 400
        
        estados_validos = ["En cartelera", "Próximamente", "Retirada"]
        if estado not in estados_validos:
            return jsonify({"error": f"El estado debe ser uno de: {', '.join(estados_validos)}"}), 400
        
        conn = get_db_connection()
        cursor = conn.execute(
            "INSERT INTO peliculas (titulo, genero, duracion, estado) VALUES (?, ?, ?, ?)",
            (titulo, genero, duracion, estado)
        )
        pelicula_id = cursor.lastrowid
        conn.commit()
        
        # Obtener la película recién creada
        nueva_pelicula = conn.execute("SELECT * FROM peliculas WHERE id = ?", (pelicula_id,)).fetchone()
        conn.close()
        
        return jsonify(dict(nueva_pelicula)), 201
    except Exception as e:
        return jsonify({"error": f"Error al agregar película: {str(e)}"}), 500

# PUT - actualizar película completa
@app.route("/peliculas/<int:pelicula_id>", methods=["PUT"])
def actualizar_pelicula(pelicula_id):
    try:
        datos = request.get_json()
        
        # Validaciones
        titulo = datos.get("titulo", "").strip()
        genero = datos.get("genero", "").strip()
        duracion = datos.get("duracion")
        estado = datos.get("estado", "").strip()
        
        if not titulo:
            return jsonify({"error": "El título no puede estar vacío"}), 400
        
        if not genero:
            return jsonify({"error": "El género no puede estar vacío"}), 400
        
        if not duracion or not isinstance(duracion, int) or duracion <= 0:
            return jsonify({"error": "La duración debe ser un número positivo"}), 400
        
        estados_validos = ["En cartelera", "Próximamente", "Retirada"]
        if estado not in estados_validos:
            return jsonify({"error": f"El estado debe ser uno de: {', '.join(estados_validos)}"}), 400
        
        conn = get_db_connection()
        
        # Verificar que la película existe
        pelicula_existente = conn.execute("SELECT * FROM peliculas WHERE id = ?", (pelicula_id,)).fetchone()
        if pelicula_existente is None:
            conn.close()
            return jsonify({"error": "Película no encontrada"}), 404
        
        # Actualizar la película
        conn.execute(
            "UPDATE peliculas SET titulo = ?, genero = ?, duracion = ?, estado = ? WHERE id = ?",
            (titulo, genero, duracion, estado, pelicula_id)
        )
        conn.commit()
        
        # Obtener la película actualizada
        pelicula_actualizada = conn.execute("SELECT * FROM peliculas WHERE id = ?", (pelicula_id,)).fetchone()
        conn.close()
        
        return jsonify(dict(pelicula_actualizada)), 200
    except Exception as e:
        return jsonify({"error": f"Error al actualizar película: {str(e)}"}), 500

# PATCH - actualizar estado de película
@app.route("/peliculas/<int:pelicula_id>", methods=["PATCH"])
def cambiar_estado_pelicula(pelicula_id):
    try:
        datos = request.get_json()
        nuevo_estado = datos.get("estado", "").strip()
        
        estados_validos = ["En cartelera", "Próximamente", "Retirada"]
        if nuevo_estado not in estados_validos:
            return jsonify({"error": f"El estado debe ser uno de: {', '.join(estados_validos)}"}), 400
        
        conn = get_db_connection()
        
        # Verificar que la película existe
        pelicula_existente = conn.execute("SELECT * FROM peliculas WHERE id = ?", (pelicula_id,)).fetchone()
        if pelicula_existente is None:
            conn.close()
            return jsonify({"error": "Película no encontrada"}), 404
        
        # Actualizar solo el estado
        conn.execute("UPDATE peliculas SET estado = ? WHERE id = ?", (nuevo_estado, pelicula_id))
        conn.commit()
        
        # Obtener la película actualizada
        pelicula_actualizada = conn.execute("SELECT * FROM peliculas WHERE id = ?", (pelicula_id,)).fetchone()
        conn.close()
        
        return jsonify(dict(pelicula_actualizada)), 200
    except Exception as e:
        return jsonify({"error": f"Error al cambiar estado: {str(e)}"}), 500

# DELETE - eliminar película
@app.route("/peliculas/<int:pelicula_id>", methods=["DELETE"])
def eliminar_pelicula(pelicula_id):
    try:
        conn = get_db_connection()
        
        # Verificar que la película existe
        pelicula_existente = conn.execute("SELECT * FROM peliculas WHERE id = ?", (pelicula_id,)).fetchone()
        if pelicula_existente is None:
            conn.close()
            return jsonify({"error": "Película no encontrada"}), 404
        
        # Eliminar la película
        conn.execute("DELETE FROM peliculas WHERE id = ?", (pelicula_id,))
        conn.commit()
        conn.close()
        
        return "", 204
    except Exception as e:
        return jsonify({"error": f"Error al eliminar película: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(debug=True)
