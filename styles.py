class AppStyles:

    PRIMARY = "#2E8B57"  
    OUT_OF_STOCK = "#ADD8E6"  #
    DISCOUNT_PRICE = "red"  
    FINAL_PRICE = "black" 
    MAIN_WINDOW = """
        QMainWindow {
            background-color: #f0f0f0;
        }
    """
    
    HEADER = """
        QLabel {
            font-size: 18px;
            font-weight: bold;
            padding: 10px;
        }
    """
    
    BUTTON = """
        QPushButton {
            background-color: #4CAF50;
            border: none;
            color: white;
            padding: 8px 16px;
            text-align: center;
            text-decoration: none;
            font-size: 14px;
            margin: 4px 2px;
            border-radius: 4px;
        }
        QPushButton:hover {
            background-color: #45a049;
        }
        QPushButton:pressed {
            background-color: #3d8b40;
        }
        QPushButton:disabled {
            background-color: #cccccc;
        }
    """
    
    BACK_BUTTON = """
        QPushButton {
            background-color: #f44336;
            border: none;
            color: white;
            padding: 8px 16px;
            text-align: center;
            text-decoration: none;
            font-size: 14px;
            margin: 4px 2px;
            border-radius: 4px;
        }
        QPushButton:hover {
            background-color: #d32f2f;
        }
    """
    
    DELETE_BUTTON = """
        QPushButton {
            background-color: #ff4444;
            border: none;
            color: white;
            padding: 4px 8px;
            text-align: center;
            text-decoration: none;
            font-size: 12px;
            border-radius: 3px;
        }
        QPushButton:hover {
            background-color: #cc0000;
        }
    """
    
    LINE_EDIT = """
        QLineEdit, QTextEdit, QComboBox {
            padding: 5px;
            border: 1px solid #ccc;
            border-radius: 4px;
            font-size: 12px;
        }
        QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
            border-color: #4CAF50;
        }
    """
    
    HIGH_DISCOUNT_ROW = """
        QTableWidget::item {
            background-color: #2E8B57;
            color: white;
        }
    """
    
    OUT_OF_STOCK_ROW = """
        QTableWidget::item {
            background-color: #ADD8E6;
            color: black;
        }
    """

    @staticmethod
    def get_discount_styles(is_high_discount: bool = False, is_in_stock: bool = True):
     
        if not is_in_stock:
            return "background-color: #ADD8E6;"
        elif is_high_discount:
            return "background-color: #2E8B57; color: white;"
        return ""