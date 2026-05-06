import sys
from PyQt5.QtWidgets import QApplication
import qdarktheme
from database.database import init_db
from views.login_view import LoginWindow

def main():
    # Inicializar Base de Datos
    init_db()

    app = QApplication(sys.argv)
    
    # Aplicar tema claro moderno con acento azul
    qdarktheme.setup_theme(
        "light", 
        corner_shape="rounded", 
        custom_colors={"primary": "#2d89ef"}
    )

    # Iniciar ventana de login
    login_window = LoginWindow()
    login_window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
