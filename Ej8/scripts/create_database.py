import sqlite3

def create_database():
    conn = sqlite3.connect("cine.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS peliculas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            genero TEXT NOT NULL,
            duracion INTEGER NOT NULL,
            estado TEXT NOT NULL CHECK (estado IN ('En cartelera', 'Próximamente', 'Retirada'))
        )
    """)
    
    # Insertar algunas películas de ejemplo
    peliculas_ejemplo = [
        ("El Padrino", "Drama", 175, "En cartelera"),
        ("Blade Runner 2049", "Ciencia Ficción", 164, "En cartelera"),
        ("Dune: Parte Dos", "Ciencia Ficción", 166, "Próximamente"),
        ("Casablanca", "Romance", 102, "Retirada")
    ]
    
    conn.executemany(
        "INSERT INTO peliculas (titulo, genero, duracion, estado) VALUES (?, ?, ?, ?)",
        peliculas_ejemplo
    )
    
    conn.commit()
    conn.close()
    print("Base de datos creada exitosamente con películas de ejemplo")

if __name__ == "__main__":
    create_database()
