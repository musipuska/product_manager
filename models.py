from dataclasses import dataclass
from typing import Optional

@dataclass
class Product:
  
    id: Optional[int]
    article: str
    photo: str
    name: str
    category: str
    description: str
    manufacturer: str
    supplier: str
    price: float
    unit: str
    stock_quantity: int
    discount: float
    
    @property
    def final_price(self) -> float:
      
        return self.price * (1 - self.discount / 100)
    
    @property
    def has_discount(self) -> bool:
       
        return self.discount > 0
    
    @property
    def is_in_stock(self) -> bool:
      
        return self.stock_quantity > 0
    
    @property
    def is_high_discount(self) -> bool:
     
        return self.discount > 15
    
    def to_dict(self) -> dict:
      
        return {
            'id': self.id,
            'article': self.article,
            'photo': self.photo,
            'name': self.name,
            'category': self.category,
            'description': self.description,
            'manufacturer': self.manufacturer,
            'supplier': self.supplier,
            'price': self.price,
            'unit': self.unit,
            'stock_quantity': self.stock_quantity,
            'discount': self.discount
        }
    
    @staticmethod
    def from_dict(data: dict) -> 'Product':
    
        return Product(
            id=data.get('id'),
            article=data['article'],
            photo=data.get('photo', ''),
            name=data['name'],
            category=data['category'],
            description=data.get('description', ''),
            manufacturer=data['manufacturer'],
            supplier=data.get('supplier', ''),
            price=float(data['price']),
            unit=data.get('unit', 'шт'),
            stock_quantity=int(data['stock_quantity']),
            discount=float(data.get('discount', 0))
        )