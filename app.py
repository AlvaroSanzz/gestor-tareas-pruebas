"""Punto de entrada de la aplicación.

Se ejecuta con un solo comando (RNF-03):

    python app.py

y la aplicación queda disponible en http://127.0.0.1:5000
"""

from gestor import create_app

# Se crea la aplicación con la configuración por defecto.
app = create_app()

if __name__ == "__main__":
    # debug=True recarga el servidor al cambiar el código y muestra los errores
    # en detalle. Es adecuado porque la aplicación solo se ejecuta en local
    # (127.0.0.1) y no se despliega en un servidor público.
    app.run(host="127.0.0.1", port=5000, debug=True)
