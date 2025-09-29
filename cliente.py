import requests

API = "http://127.0.0.1:5000"

def registrar_usuario():
    u = input("Usuario nuevo: ")
    p = input("Contraseña: ")
    r = requests.post(f"{API}/registro", json={"usuario": u, "contraseña": p})
    print(r.status_code, r.json() if r.headers.get("content-type","").startswith("application/json") else r.text)

def iniciar_sesion():
    u = input("Usuario: ")
    p = input("Contraseña: ")
    r = requests.post(f"{API}/login", json={"usuario": u, "contraseña": p})
    print(r.status_code, r.json() if r.headers.get("content-type","").startswith("application/json") else r.text)

def ver_tareas():
    u = input("Usuario: ")
    p = input("Contraseña: ")
    r = requests.get(f"{API}/tareas", auth=(u, p))
    print("Status:", r.status_code)
    if r.status_code == 200:
        print("Ha accedido a /tareas.")
        print("\nAbrir en http://127.0.0.1:5000/tareas e iniciar sesion")
    elif r.status_code == 401:
        print("Error de inicio.")
    else:
        print("Error al acceder a /tareas.")

def menu():
    while True:
        print("\n1) Registrar  2) Login  3) Ver /tareas  q) Salir")
        op = input("> ").strip().lower()
        if op == "1": registrar_usuario()
        elif op == "2": iniciar_sesion()
        elif op == "3": ver_tareas()
        elif op == "q": break
        else: print("Opción inválida")

if __name__ == "__main__":
    menu()
