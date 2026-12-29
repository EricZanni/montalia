import json, subprocess, sys
from pathlib import Path
M, C = Path(sys.argv[1]) / "motor", Path("prueba-buscar")
sys.stdout.reconfigure(encoding="utf-8")
T = """Bienvenidos a un nuevo programa. Hoy hablamos de lecturas para el invierno. Empezamos con Don Quijote, que escribió Miguel de Cervantes en Madrid.
Como siempre, luego hablamos de otra cosa. Después leeremos La Isla del Tesoro, una aventura de piratas. Y he leído Cien años de soledad, de Gabriel García Márquez, que vivió en Barcelona.
García Márquez nació en Colombia. Un amigo me dijo que Lorca es mejor. También me gustó la novela El resplandor, de Stephen King. Juan y María fueron a Granada con Ana.
El libro se llama Hábitos atómicos y lo escribió James Clear. Entonces fuimos a Machu Picchu. Vida solo hay una. Leí La sombra del viento en París, delante de la Torre Eiffel. Federico García Lorca murió en 1936.
Picasso pintó el Guernica. Aquí termina el programa. Paz para todos, dijo Marcos."""
C.mkdir(exist_ok=True)
W, t = [], 0.
for p in T.split():
    W.append({"p": p, "t": round(t, 2), "f": round(t + .3, 2)})
    t += .4 + (.5 if p[-1] in ".?!" else 0)
(C / "aaaaaaaa.json").write_text(json.dumps(W), encoding="utf-8")
(C / "proyecto.json").write_text(json.dumps({"id": "x", "respuestas": {"idioma": "es"}, "clips": [{"id": "aaaaaaaa"}], "imagenes": []}), encoding="utf-8")
r = subprocess.run([sys.executable, "-X", "utf8", str(M / "buscar.py"), str(C)], capture_output=True, text=True, encoding="utf-8")
for l in r.stdout.splitlines():
    if l[0] == "+":
        d = json.loads(l[1:])
        print(d["que"], "|", d["nombre"], "|", d["alias"], "|", d["credito"][:170])
    elif "%" not in l:
        print(l)
n = sum(l[0] == "+" for l in r.stdout.splitlines() if l)
print("ENCONTRADAS", n, r.returncode)
print(r.stderr[-1500:])
sys.exit(n < 10)
