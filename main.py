from cassandra.cluster import Cluster
import uuid
import random

# ==============================
# CQL Statements
# ==============================
CREATE_KEYSPACE = """
CREATE KEYSPACE IF NOT EXISTS movie
WITH replication = {'class': 'SimpleStrategy', 'replication_factor': '1'}
"""
CREATE_TABLE_MOVIE_BY_TITLE = """
CREATE TABLE IF NOT EXISTS movie_by_title (
    movie_id uuid,
    title text,
    release_year int,
    genre text,
    rating float,
    director text,
    PRIMARY KEY ((title), release_year)
);
"""
CREATE_TABLE_MOVIE_BY_GENRE = """
CREATE TABLE IF NOT EXISTS movie_by_genre (
    movie_id uuid,
    title text,
    release_year int,
    genre text,
    rating float,
    director text,
    PRIMARY KEY ((genre), rating)
) ;
"""
INSERT_MOVIE_TITLE = """
    INSERT INTO movie_by_title (movie_id, title, release_year, genre, rating, director) 
    VALUES (?, ?, ?, ?, ?, ?)
"""
INSERT_MOVIE_GENRE = """
    INSERT INTO movie_by_genre (movie_id, title, release_year, genre, rating, director) 
    VALUES (?, ?, ?, ?, ?, ?)
"""
TRUNCATE_MOVIE_TITLE = "TRUNCATE movie_by_title"
TRUNCATE_MOVIE_GENRE ="TRUNCATE movie_by_genre"

SELECT_BY_TITLE = "SELECT * FROM movie_by_title WHERE title = ?"
SELECT_BY_GENRE = "SELECT * FROM movie_by_genre WHERE genre = ?"
UPDATE_MOVIE_DIRECTOR_TITLE = """
    UPDATE movie_by_title 
    SET director = ? 
    WHERE title = ? AND release_year = ?
"""
UPDATE_MOVIE_FIELD_BOTH = ""

# ==============================
# Funciones base
# ==============================
def create_keyspace_and_tables(session):
    #para el key
    session.execute(CREATE_KEYSPACE)
    session.set_keyspace("movie")
    #tabla consulta uno
    session.execute(CREATE_TABLE_MOVIE_BY_TITLE)
    #tabla consulta dos
    session.execute(CREATE_TABLE_MOVIE_BY_GENRE)

def insert_movie(session, title, year, director, genre, rating):
    m_id = uuid.uuid4()
    stmt_title = session.prepare(INSERT_MOVIE_TITLE)
    stmt_genre = session.prepare(INSERT_MOVIE_GENRE)
#ambas tablas
    session.execute(stmt_title, (m_id, title, year, genre, rating, director))
    session.execute(stmt_genre, (m_id, title, year, genre, rating, director))
    print(f"Insertado: {title} ({year})  {genre}  {rating}")


def query_by_title(session, title):
    stmt = session.prepare(SELECT_BY_TITLE)
    rows = session.execute(stmt, [title])
    for r in rows:
        print(f"Encontrado: {r.title}, Año: {r.release_year}, Director: {r.director}, Rating: {r.rating}")

def query_by_genre(session, genre):
    stmt = session.prepare(SELECT_BY_GENRE)
    #lista genero
    rows = session.execute(stmt, [genre])
    print(f" Películas de genero: {genre} ")
    for r in rows:
        print(f"Rating: {r.rating}  {r.title}  {r.release_year}  {r.director}")
def update_movie_director(session, title, year, new_director):
    stmt = session.prepare(UPDATE_MOVIE_DIRECTOR_TITLE)
    session.execute(stmt, (new_director, title, year))


def update_movie_field_both(session, title, genre, rating, year, field, new_value):
    # Esta función actualiza el mismo campo en ambas tablas
    pass  

def delete_movies(session):
    session.execute("TRUNCATE movie_by_title")
    session.execute("TRUNCATE movie_by_genre")

# ==============================
# Menú
# ==============================
def main():
    cluster = Cluster(['127.0.0.1'])
    session = cluster.connect()

    create_keyspace_and_tables(session)

    while True:
        print("\n=== Movie Database Menu ===")
        print("1. Insertar películas")
        print("2. Consultar por título")
        print("3. Consultar por género")
        print("4. Actualizar director en movie_by_title")
        print("5. Actualizar campos en dos registros")
        print("6. Eliminar todas las películas")
        print("0. Salir")

        choice = input("Seleccione opción: ")

        if choice == "1":
            #mis datos
            lista_directores = ["Christopher Nolan", "Quentin Tarantino", "Greta Gerwig", "Martin Scorsese",
                                "Steven Spielberg"]
            lista_generos = ["Sci-Fi", "Drama", "Action", "Comedy", "Thriller"]

            for i in range(10):
                # Genero datos
                title = f"Movie_{i + 1}"
                year = random.randint(1990, 2024)
                director = random.choice(lista_directores)
                genre = random.choice(lista_generos)
                rating = round(random.uniform(5.0, 10.0), 1)
                # funcion
                insert_movie(session, title, year, director, genre, rating)
            pass
        elif choice == "2":
            # Query películas por título
            title = input("Ingresa el Título  ejemplo Movie_1: ")
            query_by_title(session, title)
        elif choice == "3":
            # Query películas por género
            genre = input("Ingresa el Genero : ")
            query_by_genre(session, genre)
        elif choice == "4":
            title = input("Ingresa el título de la película: ")
            year = int(input("Ingresa el año de lanzamiento: "))
            new_director = input("Ingresa el nombre del nuevo director: ")
            update_movie_director(session, title, year, new_director)
        elif choice == "5":
            field = ''
            new_value = ''
            rating = ''
            genre = ''
            title = ''
            year = ''
            update_movie_field_both(session, title, genre, rating, year, field, new_value)
        elif choice == "6":

            delete_movies(session)
            print(" se vacio la base de datos ")
        elif choice == '0':
            cluster.shutdown()
        else:
            print("Opción inválida")

if __name__ == "__main__":
    main()
