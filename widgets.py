from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
    QTableWidgetItem, QPushButton, QLabel, QLineEdit, QTextEdit,
    QComboBox, QFileDialog, QMessageBox, QHeaderView, QScrollArea,
    QFrame, QGridLayout, QGroupBox, QFormLayout
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QPixmap, QFont, QIcon
from typing import List, Dict
import os

from database import Database
from models import Product
from utils import load_image, copy_image, generate_article, validate_price, validate_stock, validate_discount
from styles import AppStyles


class MainWindow(QMainWindow):
    """Главное окно приложения - Список товаров"""
    
    def __init__(self, db: Database):
        super().__init__()
        self.db = db
        self.current_window = None
        self.init_ui()
        self.load_products()
    
    def init_ui(self):
        """Инициализация интерфейса"""
        self.setWindowTitle("Учёт товаров - Список товаров")
        self.setGeometry(100, 100, 1200, 700)
        self.setStyleSheet(AppStyles.MAIN_WINDOW)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        header_label = QLabel("Список товаров")
        header_label.setStyleSheet(AppStyles.HEADER)
        header_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(header_label)
        
        button_layout = QHBoxLayout()
        
        add_button = QPushButton("➕ Добавить товар")
        add_button.setStyleSheet(AppStyles.BUTTON)
        add_button.clicked.connect(self.open_add_window)
        button_layout.addWidget(add_button)
        
        refresh_button = QPushButton("🔄 Обновить")
        refresh_button.setStyleSheet(AppStyles.BUTTON)
        refresh_button.clicked.connect(self.load_products)
        button_layout.addWidget(refresh_button)
        
        button_layout.addStretch()
        main_layout.addLayout(button_layout)
        
        self.table = QTableWidget()
        self.table.setColumnCount(10)
        self.table.setHorizontalHeaderLabels([
            "Фото", "Наименование", "Категория", "Описание",
            "Производитель", "Поставщик", "Цена", "Ед. изм.",
            "Кол-во", "Скидка"
        ])
        self.table.setAlternatingRowColors(True)
        self.table.setSortingEnabled(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(8, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(9, QHeaderView.ResizeMode.ResizeToContents)
        
        self.table.doubleClicked.connect(self.open_edit_window)
        main_layout.addWidget(self.table)
        
        self.status_label = QLabel("Готов")
        main_layout.addWidget(self.status_label)
    
    def load_products(self):
        """Загрузка товаров в таблицу"""
        self.status_label.setText("Загрузка данных...")
        
        products = self.db.get_all_products()
        self.table.setRowCount(len(products))
        
        for row, product_data in enumerate(products):
            product = Product.from_dict(product_data)
            self.add_product_to_table(row, product)
        
        self.status_label.setText(f"Загружено товаров: {len(products)}")
    
    def add_product_to_table(self, row: int, product: Product):
        """Добавление товара в таблицу с полным соответствием заданию"""
        
        # 1. ФОТО
        photo_item = QTableWidgetItem()
        pixmap = load_image(product.photo, 80, 80)
        photo_item.setData(Qt.ItemDataRole.DecorationRole, pixmap)
        self.table.setItem(row, 0, photo_item)
        
        # 2. НАИМЕНОВАНИЕ
        name_item = QTableWidgetItem(product.name)
        self.table.setItem(row, 1, name_item)
        
        # 3. КАТЕГОРИЯ
        category_item = QTableWidgetItem(product.category)
        self.table.setItem(row, 2, category_item)
        
        # 4. ОПИСАНИЕ
        desc_short = product.description[:50] + "..." if len(product.description) > 50 else product.description
        desc_item = QTableWidgetItem(desc_short)
        desc_item.setToolTip(product.description)
        self.table.setItem(row, 3, desc_item)
        
        # 5. ПРОИЗВОДИТЕЛЬ
        manufacturer_item = QTableWidgetItem(product.manufacturer)
        self.table.setItem(row, 4, manufacturer_item)
        
        # 6. ПОСТАВЩИК
        supplier_item = QTableWidgetItem(product.supplier)
        self.table.setItem(row, 5, supplier_item)
        
        # 7. ЦЕНА - перечёркнутая красная + новая чёрная (если есть скидка)
        price_widget = None
        price_label = None
        
        if product.has_discount:
            # Создаём виджет с HTML для отображения цены
            price_widget = QWidget()
            price_layout = QHBoxLayout()
            price_layout.setContentsMargins(5, 0, 5, 0)
            price_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            
            price_label = QLabel()
            # Старая цена - красная и перечёркнутая, новая - чёрная
            html_price = f'''
            <div style="text-align: center;">
                <span style="text-decoration: line-through; color: red; font-size: 12px;">
                    {product.price:.2f}
                </span>
                <span style="color: black; font-weight: bold; font-size: 13px; margin-left: 5px;">
                    {product.final_price:.2f}
                </span>
            </div>
            '''
            price_label.setText(html_price)
            price_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            price_layout.addWidget(price_label)
            price_widget.setLayout(price_layout)
            self.table.setCellWidget(row, 6, price_widget)
        else:
            price_item = QTableWidgetItem(f"{product.price:.2f}")
            self.table.setItem(row, 6, price_item)
        
        # 8. ЕДИНИЦА ИЗМЕРЕНИЯ
        unit_item = QTableWidgetItem(product.unit)
        self.table.setItem(row, 7, unit_item)
        
        # 9. КОЛИЧЕСТВО НА СКЛАДЕ
        stock_item = QTableWidgetItem(str(product.stock_quantity))
        self.table.setItem(row, 8, stock_item)
        
        # 10. СКИДКА
        discount_item = QTableWidgetItem(f"{product.discount:.1f}%")
        self.table.setItem(row, 9, discount_item)
        
        # ===== ПРИМЕНЕНИЕ СТИЛЕЙ К СТРОКЕ =====
        
        # Условие 1: Если товара нет на складе (количество = 0) - голубой #ADD8E6
        if not product.is_in_stock:
            for col in range(self.table.columnCount()):
                item = self.table.item(row, col)
                if item:
                    item.setBackground(Qt.GlobalColor.cyan)  # #ADD8E6
            # Для ячейки с ценой (виджет)
            if product.has_discount and price_widget:
                price_widget.setStyleSheet("background-color: #ADD8E6;")
        
        # Условие 2: Если скидка > 15% - зелёный #2E8B57
        elif product.is_high_discount:
            for col in range(self.table.columnCount()):
                item = self.table.item(row, col)
                if item:
                    item.setBackground(Qt.GlobalColor.darkGreen)  # #2E8B57
                    item.setForeground(Qt.GlobalColor.white)
            # Для ячейки с ценой (виджет)
            if product.has_discount and price_widget and price_label:
                price_widget.setStyleSheet("background-color: #2E8B57;")
                price_label.setStyleSheet("color: white;")
    
    def open_add_window(self):
        """Открытие окна добавления товара"""
        self.add_window = AddProductWindow(self.db, parent=self)
        self.add_window.show()
        self.hide()
    
    def open_edit_window(self):
        """Открытие окна редактирования товара"""
        selected_row = self.table.currentRow()
        if selected_row >= 0:
            product_id = self.get_product_id_from_row(selected_row)
            if product_id:
                self.edit_window = EditProductWindow(self.db, product_id, parent=self)
                self.edit_window.show()
                self.hide()
    
    def get_product_id_from_row(self, row: int) -> int:
        """Получение ID товара из выбранной строки"""
        products = self.db.get_all_products()
        if row < len(products):
            return products[row]['id']
        return None
    
    def refresh(self):
        """Обновление данных"""
        self.load_products()
        self.show()
    
    def show_products(self):
        """Показать список товаров"""
        self.show()
        self.load_products()


class BaseProductWindow(QWidget):
    """Базовый класс для окон добавления/редактирования товаров"""
    
    def __init__(self, db: Database, parent: MainWindow = None, title: str = "Товар"):
        super().__init__()
        self.db = db
        self.parent_window = parent
        self.photo_path = ""
        self.setWindowTitle(f"Учёт товаров - {title}")
        self.setGeometry(200, 200, 800, 700)
        self.setStyleSheet(AppStyles.MAIN_WINDOW)
        
        self.fields = {}
        self.form_layout = None
        self.init_ui()
        self.load_categories_and_manufacturers()
    
    def init_ui(self):
        """Инициализация интерфейса"""
        main_layout = QVBoxLayout()
        self.setLayout(main_layout)
        
        header_label = QLabel(self.windowTitle())
        header_label.setStyleSheet(AppStyles.HEADER)
        header_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(header_label)
        
        form_widget = QWidget()
        self.form_layout = QFormLayout()
        form_widget.setLayout(self.form_layout)
        main_layout.addWidget(form_widget)
        
        # Фото
        photo_layout = QHBoxLayout()
        self.photo_label = QLabel("Фото не выбрано")
        self.photo_label.setFixedSize(150, 150)
        self.photo_label.setStyleSheet("border: 1px solid #ccc; background-color: white;")
        self.photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        photo_layout.addWidget(self.photo_label)
        
        photo_buttons = QVBoxLayout()
        load_photo_btn = QPushButton("Загрузить фото")
        load_photo_btn.setStyleSheet(AppStyles.BUTTON)
        load_photo_btn.clicked.connect(self.load_photo)
        photo_buttons.addWidget(load_photo_btn)
        
        clear_photo_btn = QPushButton("Очистить фото")
        clear_photo_btn.setStyleSheet(AppStyles.DELETE_BUTTON)
        clear_photo_btn.clicked.connect(self.clear_photo)
        photo_buttons.addWidget(clear_photo_btn)
        
        photo_layout.addLayout(photo_buttons)
        photo_layout.addStretch()
        self.form_layout.addRow("Фото:", photo_layout)
        
        # Наименование
        self.fields['name'] = QLineEdit()
        self.fields['name'].setStyleSheet(AppStyles.LINE_EDIT)
        self.form_layout.addRow("Наименование:", self.fields['name'])
        
        # Категория
        self.fields['category'] = QComboBox()
        self.fields['category'].setEditable(True)
        self.fields['category'].setStyleSheet(AppStyles.LINE_EDIT)
        self.form_layout.addRow("Категория:", self.fields['category'])
        
        # Описание
        self.fields['description'] = QTextEdit()
        self.fields['description'].setMaximumHeight(100)
        self.fields['description'].setStyleSheet(AppStyles.LINE_EDIT)
        self.form_layout.addRow("Описание:", self.fields['description'])
        
        # Производитель
        self.fields['manufacturer'] = QComboBox()
        self.fields['manufacturer'].setEditable(True)
        self.fields['manufacturer'].setStyleSheet(AppStyles.LINE_EDIT)
        self.form_layout.addRow("Производитель:", self.fields['manufacturer'])
        
        # Поставщик
        self.fields['supplier'] = QLineEdit()
        self.fields['supplier'].setStyleSheet(AppStyles.LINE_EDIT)
        self.form_layout.addRow("Поставщик:", self.fields['supplier'])
        
        # Цена
        self.fields['price'] = QLineEdit()
        self.fields['price'].setStyleSheet(AppStyles.LINE_EDIT)
        self.fields['price'].setPlaceholderText("0.00")
        self.form_layout.addRow("Цена (руб.):", self.fields['price'])
        
        # Единица измерения
        self.fields['unit'] = QComboBox()
        self.fields['unit'].addItems(["шт", "кг", "л", "м", "уп"])
        self.fields['unit'].setEditable(True)
        self.fields['unit'].setStyleSheet(AppStyles.LINE_EDIT)
        self.form_layout.addRow("Ед. изм.:", self.fields['unit'])
        
        # Количество
        self.fields['stock_quantity'] = QLineEdit()
        self.fields['stock_quantity'].setStyleSheet(AppStyles.LINE_EDIT)
        self.fields['stock_quantity'].setPlaceholderText("0")
        self.form_layout.addRow("Количество:", self.fields['stock_quantity'])
        
        # Скидка
        self.fields['discount'] = QLineEdit()
        self.fields['discount'].setStyleSheet(AppStyles.LINE_EDIT)
        self.fields['discount'].setPlaceholderText("0")
        self.form_layout.addRow("Скидка (%):", self.fields['discount'])
        
        # Кнопки
        button_layout = QHBoxLayout()
        
        back_button = QPushButton("← Назад")
        back_button.setStyleSheet(AppStyles.BACK_BUTTON)
        back_button.clicked.connect(self.go_back)
        button_layout.addWidget(back_button)
        
        button_layout.addStretch()
        
        self.save_button = QPushButton("💾 Сохранить")
        self.save_button.setStyleSheet(AppStyles.BUTTON)
        self.save_button.clicked.connect(self.save_product)
        button_layout.addWidget(self.save_button)
        
        main_layout.addLayout(button_layout)
    
    def load_categories_and_manufacturers(self):
        """Загрузка категорий и производителей"""
        categories = self.db.get_categories()
        manufacturers = self.db.get_manufacturers()
        
        self.fields['category'].addItems(categories)
        self.fields['manufacturer'].addItems(manufacturers)
    
    def load_photo(self):
        """Загрузка фото"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Выберите фото", "", "Изображения (*.png *.jpg *.jpeg *.bmp *.gif)"
        )
        if file_path:
            self.photo_path = file_path
            pixmap = QPixmap(file_path)
            if not pixmap.isNull():
                scaled = pixmap.scaled(150, 150, Qt.AspectRatioMode.KeepAspectRatio)
                self.photo_label.setPixmap(scaled)
                self.photo_label.setText("")
    
    def clear_photo(self):
        """Очистка фото"""
        self.photo_path = ""
        self.photo_label.clear()
        self.photo_label.setText("Фото не выбрано")
    
    def go_back(self):
        """Возврат к списку товаров"""
        self.close()
        if self.parent_window:
            self.parent_window.show()
    
    def validate_fields(self) -> bool:
        """Валидация полей"""
        if not self.fields['name'].text().strip():
            QMessageBox.warning(self, "Ошибка", "Наименование обязательно для заполнения")
            return False
        
        if not self.fields['category'].currentText().strip():
            QMessageBox.warning(self, "Ошибка", "Категория обязательна для заполнения")
            return False
        
        if not self.fields['manufacturer'].currentText().strip():
            QMessageBox.warning(self, "Ошибка", "Производитель обязателен для заполнения")
            return False
        
        try:
            price = float(self.fields['price'].text().strip())
            if not validate_price(price):
                QMessageBox.warning(self, "Ошибка", "Цена не может быть отрицательной")
                return False
        except ValueError:
            QMessageBox.warning(self, "Ошибка", "Некорректный формат цены")
            return False
        
        try:
            stock = int(self.fields['stock_quantity'].text().strip())
            if not validate_stock(stock):
                QMessageBox.warning(self, "Ошибка", "Количество не может быть отрицательным")
                return False
        except ValueError:
            QMessageBox.warning(self, "Ошибка", "Некорректный формат количества")
            return False
        
        try:
            discount_text = self.fields['discount'].text().strip()
            discount = float(discount_text) if discount_text else 0
            if not validate_discount(discount):
                QMessageBox.warning(self, "Ошибка", "Скидка должна быть в диапазоне 0-100%")
                return False
        except ValueError:
            QMessageBox.warning(self, "Ошибка", "Некорректный формат скидки")
            return False
        
        return True
    
    def get_product_data(self) -> dict:
        """Получение данных из формы"""
        return {
            'name': self.fields['name'].text().strip(),
            'category': self.fields['category'].currentText().strip(),
            'description': self.fields['description'].toPlainText().strip(),
            'manufacturer': self.fields['manufacturer'].currentText().strip(),
            'supplier': self.fields['supplier'].text().strip(),
            'price': float(self.fields['price'].text().strip()),
            'unit': self.fields['unit'].currentText().strip(),
            'stock_quantity': int(self.fields['stock_quantity'].text().strip()),
            'discount': float(self.fields['discount'].text().strip() or 0)
        }
    
    def save_product(self):
        """Сохранение товара (должен быть переопределён)"""
        pass


class AddProductWindow(BaseProductWindow):
    """Окно добавления товара"""
    
    def __init__(self, db: Database, parent: MainWindow = None):
        super().__init__(db, parent, "Добавление товара")
        
        article_label = QLabel("Артикул будет сгенерирован автоматически")
        article_label.setStyleSheet("color: #666; font-style: italic;")
        
        if self.form_layout:
            article_widget = QWidget()
            article_layout = QHBoxLayout()
            article_layout.addWidget(article_label)
            article_layout.addStretch()
            article_widget.setLayout(article_layout)
            self.form_layout.insertRow(1, QLabel("Артикул:"), article_widget)
    
    def save_product(self):
        """Сохранение нового товара"""
        if not self.validate_fields():
            return
        
        try:
            article = generate_article()
            product_data = self.get_product_data()
            product_data['article'] = article
            
            if self.photo_path and os.path.exists(self.photo_path):
                if self.photo_path.startswith('images/'):
                    product_data['photo'] = self.photo_path
                else:
                    img_dir = "images"
                    os.makedirs(img_dir, exist_ok=True)
                    saved_path = copy_image(self.photo_path, img_dir)
                    product_data['photo'] = saved_path
            else:
                product_data['photo'] = ''
            
            self.db.insert_product(product_data)
            QMessageBox.information(self, "Успех", "Товар успешно добавлен!")
            self.go_back()
            
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось добавить товар: {str(e)}")


class EditProductWindow(BaseProductWindow):
    """Окно редактирования товара"""
    
    def __init__(self, db: Database, product_id: int, parent: MainWindow = None):
        self.product_id = product_id
        super().__init__(db, parent, "Редактирование товара")
        
        self.article_edit = QLineEdit()
        self.article_edit.setReadOnly(True)
        self.article_edit.setStyleSheet(AppStyles.LINE_EDIT + " background-color: #f0f0f0;")
        
        if self.form_layout:
            self.form_layout.insertRow(1, QLabel("Артикул:"), self.article_edit)
        
        self.load_product_data()
    
    def load_product_data(self):
        """Загрузка данных товара для редактирования"""
        product_data = self.db.get_product_by_id(self.product_id)
        if not product_data:
            QMessageBox.warning(self, "Ошибка", "Товар не найден")
            self.go_back()
            return
        
        product = Product.from_dict(product_data)
        
        self.article_edit.setText(product.article)
        self.fields['name'].setText(product.name)
        
        index = self.fields['category'].findText(product.category)
        if index >= 0:
            self.fields['category'].setCurrentIndex(index)
        else:
            self.fields['category'].addItem(product.category)
            self.fields['category'].setCurrentIndex(self.fields['category'].count() - 1)
        
        self.fields['description'].setText(product.description)
        
        index = self.fields['manufacturer'].findText(product.manufacturer)
        if index >= 0:
            self.fields['manufacturer'].setCurrentIndex(index)
        else:
            self.fields['manufacturer'].addItem(product.manufacturer)
            self.fields['manufacturer'].setCurrentIndex(self.fields['manufacturer'].count() - 1)
        
        self.fields['supplier'].setText(product.supplier)
        self.fields['price'].setText(f"{product.price:.2f}")
        self.fields['stock_quantity'].setText(str(product.stock_quantity))
        self.fields['discount'].setText(f"{product.discount:.1f}")
        
        if product.photo:
            self.photo_path = product.photo
            pixmap = load_image(product.photo, 150, 150)
            if not pixmap.isNull():
                self.photo_label.setPixmap(pixmap)
                self.photo_label.setText("")
        
        main_layout = self.layout()
        if main_layout:
            for i in range(main_layout.count()):
                item = main_layout.itemAt(i)
                if item and isinstance(item, QHBoxLayout):
                    button_layout = item
                    delete_button = QPushButton("🗑️ Удалить товар")
                    delete_button.setStyleSheet(AppStyles.DELETE_BUTTON)
                    delete_button.clicked.connect(self.delete_product)
                    button_layout.insertWidget(0, delete_button)
                    break
    
    def save_product(self):
        """Сохранение изменений товара"""
        if not self.validate_fields():
            return
        
        try:
            product_data = self.get_product_data()
            
            if self.photo_path and os.path.exists(self.photo_path):
                if self.photo_path.startswith('images/'):
                    product_data['photo'] = self.photo_path
                else:
                    img_dir = "images"
                    os.makedirs(img_dir, exist_ok=True)
                    saved_path = copy_image(self.photo_path, img_dir)
                    product_data['photo'] = saved_path
            else:
                product_data['photo'] = ''
            
            self.db.update_product(self.product_id, product_data)
            QMessageBox.information(self, "Успех", "Товар успешно обновлён!")
            self.go_back()
            
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось обновить товар: {str(e)}")
    
    def delete_product(self):
        """Удаление товара"""
        reply = QMessageBox.question(
            self, "Подтверждение удаления",
            "Вы действительно хотите удалить этот товар?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.db.delete_product(self.product_id)
                QMessageBox.information(self, "Успех", "Товар успешно удалён!")
                self.go_back()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось удалить товар: {str(e)}")