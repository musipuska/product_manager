import sys
import os
from PyQt6.QtWidgets import QApplication
from database import Database
from widgets import MainWindow

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Учёт товаров")

    db = Database(
        dbname="product_manager",
        user="postgres",
        password="",  
        host="localhost",
        port="5432"
    )
    
    db.create_table()
    

    if not db.get_all_products():
        if os.path.exists("products.csv"):
            db.import_from_csv("products.csv")
    
    window = MainWindow(db)
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()