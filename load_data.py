


import os
from database import Database

def load_data():
    print("🚀 Загрузка данных из CSV в базу данных...")
    
    db = Database(
        dbname="product_manager",
        user="postgres",
        password="postgres",  # ИЗМЕНИТЕ НА СВОЙ ПАРОЛЬ
        host="localhost",
        port="5432"
    )

    db.create_table()
    
  
    existing = db.get_all_products()
    if existing:
        print(f"📊 В базе уже есть {len(existing)} товаров")
        answer = input("Очистить базу и загрузить данные из CSV? (y/n): ")
        if answer.lower() == 'y':
            for p in existing:
                db.delete_product(p['id'])
            print("🗑️  Старые данные удалены")
        else:
            print("❌ Загрузка отменена")
            db.close()
            return

    csv_file = "products.csv"
    if os.path.exists(csv_file):
        db.import_from_csv(csv_file)
    else:
        print(f"❌ Файл {csv_file} не найден!")
        db.close()
        return

    products = db.get_all_products()
    print(f"\n📊 Всего товаров в базе: {len(products)}")
    
    print("\n📋 Список товаров:")
    for p in products:
        stock = "✅" if p['stock_quantity'] > 0 else "❌"
        print(f"  {stock} {p['article']}: {p['name']} - {p['price']}₽ (скидка {p['discount']}%)")
    
    db.close()
    print("\n✅ Готово! Теперь запустите: python main.py")

if __name__ == '__main__':
    load_data()