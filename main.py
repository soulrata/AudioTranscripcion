import sys
import os
from PySide6.QtWidgets import QApplication
from gui.main_window import MainWindow

def main():
    # Ensure assets and core can be found 
    # (Usually handled by python path, but for packaged apps we might need to adjust)
    current_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.append(current_dir)
    
    app = QApplication(sys.argv)
    app.setStyle('Fusion') # Universal style
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
