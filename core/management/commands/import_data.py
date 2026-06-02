import csv
import os
from typing import Any

from django.core.management.base import BaseCommand

from core.models import Order, OrderItem, PickupPoint, Product, Role, Supplier, User, Category, Manufacturer


class Command(BaseCommand):
    def handle(self, *args: Any, **options: Any) -> str | None:
        base_path = 'db_data'

        with open(os.path.join(base_path, 'user_import.csv'), encoding='utf-8-sig') as f:
            reader = csv.DictReader(f, ['role', 'full_name', 'login', 'password'], delimiter=';')
            next(reader)
            for row in reader:
                print(row)
                if not row:
                    continue

                role_obj, _ = Role.objects.get_or_create(name=row['role'])
                if not User.objects.filter(username=row['login']).exists():
                    user = User.objects.create(
                        username=row['login'], full_name=row['full_name'], role=role_obj
                    )
                    user.set_password(str(row['password']).strip())
                    user.save()


        with open(os.path.join(base_path, 'Пункты выдачи_import.csv')) as f:
            reader = csv.DictReader(f, ['address'], delimiter=';')
            next(reader)
            for row in reader:
                print(row)
                if not row:
                    continue
                PickupPoint.objects.get_or_create(address=row['address'])


        with open(os.path.join(base_path, 'Tovar.csv'), encoding='utf-8-sig') as f:
            reader = csv.DictReader(f, [
                'article',
                'name',
                'unit',
                'price',
                'supplier',
                'manufacturer',
                'category',
                'discount',
                'quantity',
                'description',
                'photo',
            ], delimiter=';')
            next(reader)
            for row in reader:
                print(row)
                if not row:
                    continue

                man_obj, _ = Manufacturer.objects.get_or_create(name=row['manufacturer'])
                row['manufacturer'] = man_obj

                sup_obj, _ = Supplier.objects.get_or_create(name=row['supplier'])
                row['supplier'] = sup_obj

                cat_obj, _ = Category.objects.get_or_create(name=row['category'])
                row['category'] = cat_obj

                if row.get('photo') and not row['photo'].startswith('products/'):
                    row['photo'] = f'products/{row['photo']}'

                Product.objects.get_or_create(article=row['article'], defaults=row)


        with open(os.path.join(base_path, 'Заказ_import.csv'), encoding='utf-8-sig') as f:
            reader = csv.DictReader(f, ['id', 'article', 'order_date', 'delivery_date', 'pp', 'client_name', 'pickup_code', 'status'], delimiter=';')
            next(reader)
            for row in reader:
                print(row)
                if not row:
                    continue

                pp_obj = (
                    PickupPoint.objects.get(id=row['pp'])
                    if PickupPoint.objects.filter(id=row['pp']).exists()
                    else PickupPoint.objects.first()
                )

                user_obj = User.objects.get(full_name=row['client_name'])

                order, created = Order.objects.get_or_create(
                    id=row['id'],
                    defaults={
                        'order_date': '-'.join(row['order_date'].split('.')[::-1]),
                        'delivery_date': '-'.join(row['delivery_date'].split('.')[::-1]),
                        'pickup_code': row['pickup_code'],
                        'status': row['status'],
                        'user': user_obj,
                        'pickup_point': pp_obj,
                    },
                )
                if created:
                    items = row['article'].split(',')
                    for i in range(0, len(items), 2):
                        art = items[i].strip()
                        try:
                            prod = Product.objects.get(article=art)
                            OrderItem.objects.create(
                                order=order, product=prod, count=int(items[i + 1])
                            )
                        except Exception:
                            pass
