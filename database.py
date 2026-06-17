import psycopg2
from psycopg2.extras import RealDictCursor
from typing import List, Dict, Optional
import csv
import os

class Database:
    def __init__(self, dbname="product_manager", user="postgres", password="postgres", host="localhost", port="5432"):
        self.conn_params = {
            'dbname': dbname,
            'user': user,
            'password': password,
            'host': host,
            'port': port
        }
        self.connection = None
        self.connect()
    
    def connect(self):
        try:
            self.connection = psycopg2.connect(**self.conn_params)
            print("Подключение к БД успешно установлено")
        except Exception as e:
            print(f"Ошибка подключения к БД: {e}")
            raise
    
    def get_connection(self):
        if self.connection is None or self.connection.closed:
            self.connect()
        return self.connection
    
    def create_table(self):
        query = """
        CREATE TABLE IF NOT EXISTS products (
            id SERIAL PRIMARY KEY,
            article VARCHAR(20) UNIQUE NOT NULL,
            photo VARCHAR(255),
            name VARCHAR(255) NOT NULL,
            category VARCHAR(100) NOT NULL,
            description TEXT,
            manufacturer VARCHAR(100) NOT NULL,
            supplier VARCHAR(100) NOT NULL,
            price DECIMAL(10, 2) NOT NULL CHECK (price >= 0),
            unit VARCHAR(20) NOT NULL,
            stock_quantity INTEGER NOT NULL CHECK (stock_quantity >= 0),
            discount DECIMAL(5, 2) NOT NULL CHECK (discount >= 0)
        )
        """
        try:
            conn = self.get_connection()
            with conn.cursor() as cur:
                cur.execute(query)
                conn.commit()
                print("Таблица products создана/проверена")
        except Exception as e:
            print(f"Ошибка создания таблицы: {e}")
            raise
    
    def insert_product(self, product_data: Dict) -> int:
        query = """
        INSERT INTO products (article, photo, name, category, description, 
                             manufacturer, supplier, price, unit, stock_quantity, discount)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id
        """
        try:
            conn = self.get_connection()
            with conn.cursor() as cur:
                cur.execute(query, (
                    product_data['article'],
                    product_data.get('photo', ''),
                    product_data['name'],
                    product_data['category'],
                    product_data.get('description', ''),
                    product_data['manufacturer'],
                    product_data.get('supplier', ''),
                    product_data['price'],
                    product_data.get('unit', 'шт'),
                    product_data['stock_quantity'],
                    product_data.get('discount', 0)
                ))
                product_id = cur.fetchone()[0]
                conn.commit()
                return product_id
        except Exception as e:
            print(f"Ошибка вставки товара: {e}")
            raise
    
    def get_all_products(self) -> List[Dict]:
        query = "SELECT * FROM products ORDER BY id"
        try:
            conn = self.get_connection()
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query)
                return cur.fetchall()
        except Exception as e:
            print(f"Ошибка получения товаров: {e}")
            return []
    
    def get_product_by_id(self, product_id: int) -> Optional[Dict]:
        query = "SELECT * FROM products WHERE id = %s"
        try:
            conn = self.get_connection()
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, (product_id,))
                return cur.fetchone()
        except Exception as e:
            print(f"Ошибка получения товара: {e}")
            return None
    
    def get_product_by_article(self, article: str) -> Optional[Dict]:
        query = "SELECT * FROM products WHERE article = %s"
        try:
            conn = self.get_connection()
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, (article,))
                return cur.fetchone()
        except Exception as e:
            print(f"Ошибка получения товара по артикулу: {e}")
            return None
    
    def update_product(self, product_id: int, product_data: Dict):
        query = """
        UPDATE products 
        SET photo = %s, name = %s, category = %s, description = %s,
            manufacturer = %s, supplier = %s, price = %s, unit = %s,
            stock_quantity = %s, discount = %s
        WHERE id = %s
        """
        try:
            conn = self.get_connection()
            with conn.cursor() as cur:
                cur.execute(query, (
                    product_data.get('photo', ''),
                    product_data['name'],
                    product_data['category'],
                    product_data.get('description', ''),
                    product_data['manufacturer'],
                    product_data.get('supplier', ''),
                    product_data['price'],
                    product_data.get('unit', 'шт'),
                    product_data['stock_quantity'],
                    product_data.get('discount', 0),
                    product_id
                ))
                conn.commit()
        except Exception as e:
            print(f"Ошибка обновления товара: {e}")
            raise
    
    def delete_product(self, product_id: int):
        query = "DELETE FROM products WHERE id = %s"
        try:
            conn = self.get_connection()
            with conn.cursor() as cur:
                cur.execute(query, (product_id,))
                conn.commit()
        except Exception as e:
            print(f"Ошибка удаления товара: {e}")
            raise
    
    def get_categories(self) -> List[str]:
        query = "SELECT DISTINCT category FROM products ORDER BY category"
        try:
            conn = self.get_connection()
            with conn.cursor() as cur:
                cur.execute(query)
                return [row[0] for row in cur.fetchall()]
        except Exception as e:
            print(f"Ошибка получения категорий: {e}")
            return []
    
    def get_manufacturers(self) -> List[str]:
        query = "SELECT DISTINCT manufacturer FROM products ORDER BY manufacturer"
        try:
            conn = self.get_connection()
            with conn.cursor() as cur:
                cur.execute(query)
                return [row[0] for row in cur.fetchall()]
        except Exception as e:
            print(f"Ошибка получения производителей: {e}")
            return []
    
    def import_from_csv(self, csv_file: str):
        """Импорт данных из CSV файла"""
        try:
            with open(csv_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                count = 0
                for row in reader:
                    existing = self.get_product_by_article(row['article'])
                    if not existing:
                        self.insert_product({
                            'article': row['article'],
                            'photo': row['photo'],
                            'name': row['name'],
                            'category': row['category'],
                            'description': row['description'],
                            'manufacturer': row['manufacturer'],
                            'supplier': row['supplier'],
                            'price': float(row['price']),
                            'unit': row['unit'],
                            'stock_quantity': int(row['stock_quantity']),
                            'discount': float(row['discount'])
                        })
                        count += 1
            print(f"Импортировано {count} товаров из {csv_file}")
        except Exception as e:
            print(f"Ошибка импорта из CSV: {e}")
    
    def close(self):
        if self.connection:
            self.connection.close()
            print("Соединение с БД закрыто")