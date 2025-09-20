# starwars_lab.py
import os
import duckdb

def main():
    # 1) Connect (in-memory)
    con = duckdb.connect(database=":memory:")
    print("Connected to DuckDB (in-memory)")

    # 2) Create tiny Star Wars tables & seed data
    # Note: Midichlorian counts here are just demo numbers—purely for practice.
    con.execute("""
    CREATE TABLE characters(
      name VARCHAR,
      affiliation VARCHAR,  -- 'Jedi','Sith','Rebel','Empire', etc.
      species VARCHAR,
      homeworld VARCHAR,
      midichlorians INTEGER
    );
    """)

    con.execute("""
    INSERT INTO characters VALUES
      ('Luke Skywalker','Jedi','Human','Tatooine',15000),
      ('Leia Organa','Rebel','Human','Alderaan',4000),
      ('Han Solo','Rebel','Human','Corellia',3000),
      ('Darth Vader','Sith','Human','Tatooine',20000),
      ('Yoda','Jedi','Unknown','Dagobah',17500),
      ('Obi-Wan Kenobi','Jedi','Human','Stewjon',16000),
      ('Emperor Palpatine','Sith','Human','Naboo',19000);
    """)

    con.execute("""
    CREATE TABLE planets(
      name VARCHAR,
      climate VARCHAR,
      region VARCHAR
    );
    """)

    con.execute("""
    INSERT INTO planets VALUES
      ('Tatooine','desert','Outer Rim'),
      ('Alderaan','temperate','Core'),
      ('Corellia','temperate','Core'),
      ('Dagobah','swamp','Outer Rim'),
      ('Stewjon','temperate','Unknown'),
      ('Naboo','temperate','Mid Rim'),
      ('Coruscant','urban','Core');
    """)

    print("Seeded tables: characters & planets")

    # 3) Basic SELECTs & filtering
    print("\n#3) Basic SELECTs & filtering")

    print("All characters (first 5):")
    print(con.execute("SELECT * FROM characters LIMIT 5").fetchall())

    print("\nOnly Jedi (ordered by midichlorians DESC):")
    print(con.execute("""
      SELECT name, homeworld, midichlorians
      FROM characters
      WHERE affiliation = 'Jedi'
      ORDER BY midichlorians DESC
    """).fetchall())

    print("\nCase-insensitive search (ILIKE '%sky%'):")
    print(con.execute("""
      SELECT name, affiliation
      FROM characters
      WHERE name ILIKE '%sky%'
    """).fetchall())

    # 4) Aggregations (GROUP BY)
    print("\n#4) Aggregations")

    print("Count by affiliation:")
    print(con.execute("""
      SELECT affiliation, COUNT(*) AS n
      FROM characters
      GROUP BY affiliation
      ORDER BY n DESC
    """).fetchall())

    print("\nAverage midichlorians by affiliation (demo):")
    print(con.execute("""
      SELECT affiliation, CAST(AVG(midichlorians) AS INTEGER) AS avg_m_count
      FROM characters
      GROUP BY affiliation
      ORDER BY avg_m_count DESC
    """).fetchall())

    # 5) JOIN with planets
    print("\n#5) JOIN with planets")

    print("Characters with planet climate & region:")
    print(con.execute("""
      SELECT c.name, c.affiliation, c.homeworld, p.climate, p.region
      FROM characters c
      LEFT JOIN planets p ON c.homeworld = p.name
      ORDER BY c.name
    """).fetchall())

    print("\nHow many characters by planet climate?")
    print(con.execute("""
      SELECT p.climate, COUNT(*) AS n_chars
      FROM characters c
      JOIN planets p ON c.homeworld = p.name
      GROUP BY p.climate
      ORDER BY n_chars DESC
    """).fetchall())

    # 6) Save query results to Parquet & query the file
    print("\n#6) Save Jedi view to Parquet & read it back")
    os.makedirs("data", exist_ok=True)

    con.execute("""
      COPY (
        SELECT name, homeworld, midichlorians
        FROM characters
        WHERE affiliation = 'Jedi'
      ) TO 'data/jedi.parquet' (FORMAT 'parquet');
    """)
    print("Wrote Parquet → data/jedi.parquet")

    print("Querying Parquet directly (ordered by midichlorians DESC):")
    print(con.execute("SELECT * FROM 'data/jedi.parquet' ORDER BY midichlorians DESC").fetchall())

if __name__ == "__main__":
    main()